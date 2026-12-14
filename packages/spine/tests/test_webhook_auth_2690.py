"""Issue #2690 regression & security witnesses for `api/webhook_auth.py`.

Covers:
1. Duplicate-key HMAC-SHA1 splicing in `verify_twilio_signature(..., allow_form=True)`:
   - `From` + `FromCity` re-segmented into duplicate `From`
   - `To` + `ToCity` re-segmented into duplicate `To`
   - `Body` containing `"BodySTOP"` re-segmented into duplicate `Body` (`Body=STOP` opt-out injection)
   - `Body` containing `"From<number>"` re-segmented into duplicate `From`
   - Percent-encoded duplicate key (`From` + `%46rom`)
   - Exact duplicate key/value (`Body=STOP&Body=STOP`)
2. Empty-key URL/form boundary splicing, non-UTF-8 percent-decoding (`errors="strict"`),
   and malformed/duplicate query parameters.
3. Malformed / unencodable URLs (`ValueError` from `urlsplit`/`.port`,
   `UnicodeEncodeError` from lone UTF-16 surrogates) under BOTH `allow_form=False`
   and `allow_form=True`, plus raw ASGI non-UTF-8 `query_string` on
   `POST /webhooks/sms/inbound` returning clean HTTP `403` (never `500`).
4. Positive controls for lawful unique-key form webhooks (including blank values,
   UTF-8 text, and valid IPv6 host URLs) and lawful JSON (`bodySHA256`) webhooks.

Fictional data only (`555-01xx`, `example.edu`). Zero database required.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import json
import os
import pathlib
import sys
import unittest
from contextlib import contextmanager
from urllib.parse import urlencode

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import webhook_auth  # noqa: E402

SMS_SECRET = "fictional-sms-webhook-signing-key-2690"
SMS_SECRET_BYTES = SMS_SECRET.encode("utf-8")
TENANT_ID = "00000000-0000-4000-8000-000000000001"
FICTIONAL_FROM = "+12015550140"
FICTIONAL_TO = "+12015550199"
FICTIONAL_SPOOF = "+12015550188"
WEBHOOK_URL = "https://campus.example.edu/webhooks/sms/inbound"
FORM_CT = "application/x-www-form-urlencoded"

_WEBHOOK_ENV_KEYS = (
    "SPINE_WEBHOOK_REQUIRE_SIGNATURE",
    "SPINE_SMS_WEBHOOK_SECRET",
    "SPINE_SMS_WEBHOOK_URL",
    "SPINE_EMAIL_WEBHOOK_SECRET",
)


def _twilio_form_sig(
    secret: bytes, url: str, params: list[tuple[str, str]]
) -> str:
    payload = url + "".join(k + v for k, v in sorted(params, key=lambda kv: kv[0]))
    return base64.b64encode(
        hmac.new(secret, payload.encode("utf-8"), hashlib.sha1).digest()
    ).decode("ascii")


def _twilio_json_url_and_sig(
    secret: bytes, base_url: str, raw_body: bytes
) -> tuple[str, str]:
    body_sha = hashlib.sha256(raw_body).hexdigest()
    sep = "&" if "?" in base_url else "?"
    full_url = f"{base_url}{sep}bodySHA256={body_sha}"
    sig = base64.b64encode(
        hmac.new(secret, full_url.encode("utf-8"), hashlib.sha1).digest()
    ).decode("ascii")
    return full_url, sig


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


def _raw_asgi_post(
    path: str,
    query_string: bytes,
    raw_body: bytes,
    headers: list[tuple[bytes, bytes]],
) -> tuple[int, bytes]:
    async def _run() -> tuple[int, bytes]:
        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "http",
            "path": path,
            "raw_path": path.encode("ascii"),
            "query_string": query_string,
            "headers": headers,
            "server": ("testserver", 80),
        }
        body_sent = False
        status = 0
        chunks: list[bytes] = []

        async def receive():
            nonlocal body_sent
            if not body_sent:
                body_sent = True
                return {
                    "type": "http.request",
                    "body": raw_body,
                    "more_body": False,
                }
            return {"type": "http.disconnect"}

        async def send(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            elif message["type"] == "http.response.body":
                chunks.append(message.get("body", b""))

        await api.app(scope, receive, send)
        return status, b"".join(chunks)

    return asyncio.run(_run())


class TwilioDuplicateKeySplicingTests(unittest.TestCase):
    def test_from_and_from_city_duplicate_key_splice_rejected(self):
        legit_params = [
            ("Body", "hello"),
            ("From", FICTIONAL_FROM),
            ("FromCity", "NEWARK"),
            ("To", FICTIONAL_TO),
        ]
        legit_sig = _twilio_form_sig(SMS_SECRET_BYTES, WEBHOOK_URL, legit_params)
        spliced_body = urlencode(
            [
                ("Body", "hello"),
                ("From", FICTIONAL_FROM),
                ("From", "CityNEWARK"),
                ("To", FICTIONAL_TO),
            ]
        ).encode("utf-8")

        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                WEBHOOK_URL,
                spliced_body,
                legit_sig,
                content_type=FORM_CT,
                allow_form=True,
            ),
            "From/FromCity spliced into duplicate From must be rejected",
        )

    def test_to_and_to_city_duplicate_key_splice_rejected(self):
        legit_params = [
            ("Body", "hello"),
            ("From", FICTIONAL_FROM),
            ("To", FICTIONAL_TO),
            ("ToCity", "NEWARK"),
        ]
        legit_sig = _twilio_form_sig(SMS_SECRET_BYTES, WEBHOOK_URL, legit_params)
        spliced_body = urlencode(
            [
                ("Body", "hello"),
                ("From", FICTIONAL_FROM),
                ("To", FICTIONAL_TO),
                ("To", "CityNEWARK"),
            ]
        ).encode("utf-8")

        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                WEBHOOK_URL,
                spliced_body,
                legit_sig,
                content_type=FORM_CT,
                allow_form=True,
            ),
            "To/ToCity spliced into duplicate To must be rejected",
        )

    def test_body_stop_injection_via_duplicate_body_key_rejected(self):
        legit_params = [
            ("Body", "Please ignore BodySTOP"),
            ("From", FICTIONAL_FROM),
            ("To", FICTIONAL_TO),
        ]
        legit_sig = _twilio_form_sig(SMS_SECRET_BYTES, WEBHOOK_URL, legit_params)
        spliced_body = urlencode(
            [
                ("Body", "Please ignore "),
                ("Body", "STOP"),
                ("From", FICTIONAL_FROM),
                ("To", FICTIONAL_TO),
            ]
        ).encode("utf-8")

        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                WEBHOOK_URL,
                spliced_body,
                legit_sig,
                content_type=FORM_CT,
                allow_form=True,
            ),
            "Body re-segmented into duplicate Body=STOP must be rejected",
        )

    def test_body_spliced_into_duplicate_from_key_rejected(self):
        legit_params = [
            ("Body", f"hello From{FICTIONAL_SPOOF}"),
            ("From", FICTIONAL_FROM),
        ]
        legit_sig = _twilio_form_sig(SMS_SECRET_BYTES, WEBHOOK_URL, legit_params)
        spliced_body = urlencode(
            [
                ("Body", "hello "),
                ("From", FICTIONAL_SPOOF),
                ("From", FICTIONAL_FROM),
            ]
        ).encode("utf-8")

        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                WEBHOOK_URL,
                spliced_body,
                legit_sig,
                content_type=FORM_CT,
                allow_form=True,
            ),
            "Body re-segmented into duplicate From must be rejected",
        )

    def test_percent_encoded_and_exact_duplicate_form_keys_rejected(self):
        legit_params = [
            ("From", FICTIONAL_FROM),
            ("FromCity", "NEWARK"),
        ]
        legit_sig = _twilio_form_sig(SMS_SECRET_BYTES, WEBHOOK_URL, legit_params)
        # '%46rom' decodes to 'From' -> duplicate key after percent-decoding
        encoded_dup_body = f"From=%2B12015550140&%46rom=CityNEWARK".encode("utf-8")
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                WEBHOOK_URL,
                encoded_dup_body,
                legit_sig,
                content_type=FORM_CT,
                allow_form=True,
            )
        )

        exact_dup_params = [("Body", "STOP"), ("Body", "STOP")]
        exact_dup_sig = _twilio_form_sig(
            SMS_SECRET_BYTES, WEBHOOK_URL, exact_dup_params
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                WEBHOOK_URL,
                urlencode(exact_dup_params).encode("utf-8"),
                exact_dup_sig,
                content_type=FORM_CT,
                allow_form=True,
            )
        )

    def test_empty_form_key_url_boundary_splice_rejected(self):
        url_with_query = f"{WEBHOOK_URL}?source=twilio"
        legit_params = [("Body", "STOP"), ("From", FICTIONAL_FROM)]
        legit_sig = _twilio_form_sig(SMS_SECRET_BYTES, url_with_query, legit_params)
        spliced_body = urlencode(
            [("", "?source=twilio"), ("Body", "STOP"), ("From", FICTIONAL_FROM)]
        ).encode("utf-8")

        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                WEBHOOK_URL,
                spliced_body,
                legit_sig,
                content_type=FORM_CT,
                allow_form=True,
            ),
            "Empty form key smuggling URL suffix into body must be rejected",
        )

    def test_non_utf8_percent_encoded_form_body_rejected(self):
        # On unpatched parse_qsl(errors='replace'), %FF silently becomes U+FFFD.
        replacement_sig = _twilio_form_sig(
            SMS_SECRET_BYTES,
            WEBHOOK_URL,
            [("Body", "\ufffd"), ("From", FICTIONAL_FROM)],
        )
        for bad_body in (
            b"Body=%FF&From=%2B12015550140",
            b"Body=%ED%A0%80&From=%2B12015550140",
        ):
            with self.subTest(raw_body=bad_body):
                self.assertFalse(
                    webhook_auth.verify_twilio_signature(
                        SMS_SECRET_BYTES,
                        WEBHOOK_URL,
                        bad_body,
                        replacement_sig,
                        content_type=FORM_CT,
                        allow_form=True,
                    )
                )

    def test_malformed_form_bodies_rejected_cleanly(self):
        sig = _twilio_form_sig(SMS_SECRET_BYTES, WEBHOOK_URL, [("Body", "STOP")])
        for bad_body in (
            b"Body=STOP&",
            b"Body=STOP&&From=%2B12015550140",
            b"Body",
            b"=STOP",
            b"Body=STOP;From=%2B12015550140",
        ):
            with self.subTest(raw_body=bad_body):
                self.assertFalse(
                    webhook_auth.verify_twilio_signature(
                        SMS_SECRET_BYTES,
                        WEBHOOK_URL,
                        bad_body,
                        sig,
                        content_type=FORM_CT,
                        allow_form=True,
                    )
                )


class TwilioMalformedUrlAndQueryTests(unittest.TestCase):
    def test_malformed_urls_return_false_never_raise(self):
        raw_json = json.dumps(
            {"from_number": FICTIONAL_FROM, "body": "INFO"}
        ).encode("utf-8")
        body_sha = hashlib.sha256(raw_json).hexdigest()
        raw_form = urlencode([("Body", "INFO"), ("From", FICTIONAL_FROM)]).encode("utf-8")

        malformed_urls = [
            f"https://[::1/webhooks/sms/inbound?bodySHA256={body_sha}",
            f"https://host]/webhooks/sms/inbound?bodySHA256={body_sha}",
            f"https://[::1]]/webhooks/sms/inbound?bodySHA256={body_sha}",
            f"https://campus.example.edu:notaport/webhooks/sms/inbound?bodySHA256={body_sha}",
            f"https://campus.example.edu:99999/webhooks/sms/inbound?bodySHA256={body_sha}",
            f"https://campus.example.edu:-1/webhooks/sms/inbound?bodySHA256={body_sha}",
            f"https://campus.example.edu/webhooks/sms/inbound?bodySHA256={body_sha}&\ud800=1",
            f"https://campus.example.edu/\udcff/webhooks/sms/inbound?bodySHA256={body_sha}",
            "",
            "/webhooks/sms/inbound",
            "ftp://campus.example.edu/webhooks/sms/inbound",
            "https:///webhooks/sms/inbound",
            "https://campus.example.edu/webhooks/sms/inbound\r\nX-Injected: 1",
            f"https://campus.example.edu/webhooks/sms/inbound?bodySHA256={body_sha}#frag",
        ]

        for bad_url in malformed_urls:
            for allow_form, body, ct in (
                (False, raw_json, "application/json"),
                (True, raw_form, FORM_CT),
            ):
                # Compute a real HMAC whenever the URL is UTF-8 encodable so
                # acceptance cannot fail merely due to signature mismatch.
                try:
                    if allow_form:
                        sig = _twilio_form_sig(
                            SMS_SECRET_BYTES,
                            bad_url,
                            [("Body", "INFO"), ("From", FICTIONAL_FROM)],
                        )
                    else:
                        sig = base64.b64encode(
                            hmac.new(
                                SMS_SECRET_BYTES,
                                bad_url.encode("utf-8"),
                                hashlib.sha1,
                            ).digest()
                        ).decode("ascii")
                except UnicodeEncodeError:
                    sig = "AAAA"
                with self.subTest(url=repr(bad_url), allow_form=allow_form):
                    result = webhook_auth.verify_twilio_signature(
                        SMS_SECRET_BYTES,
                        bad_url,
                        body,
                        sig,
                        content_type=ct,
                        allow_form=allow_form,
                    )
                    self.assertFalse(result)

    def test_duplicate_empty_or_malformed_query_params_rejected(self):
        raw_json = json.dumps(
            {"from_number": FICTIONAL_FROM, "body": "INFO"}
        ).encode("utf-8")
        body_sha = hashlib.sha256(raw_json).hexdigest()

        bad_json_urls = [
            f"{WEBHOOK_URL}?source=twilio&source=evil&bodySHA256={body_sha}",
            f"{WEBHOOK_URL}?=smuggled&bodySHA256={body_sha}",
            f"{WEBHOOK_URL}?flagonly&bodySHA256={body_sha}",
            f"{WEBHOOK_URL}?x=%FF&bodySHA256={body_sha}",
            f"{WEBHOOK_URL}?bodySHA256={body_sha}&body%53HA256={body_sha}",
        ]
        for bad_url in bad_json_urls:
            sig = base64.b64encode(
                hmac.new(
                    SMS_SECRET_BYTES, bad_url.encode("utf-8"), hashlib.sha1
                ).digest()
            ).decode("ascii")
            with self.subTest(url=bad_url):
                self.assertFalse(
                    webhook_auth.verify_twilio_signature(
                        SMS_SECRET_BYTES,
                        bad_url,
                        raw_json,
                        sig,
                        content_type="application/json",
                        allow_form=False,
                    )
                )

        # Duplicate query key under allow_form=True also rejected
        dup_query_url = f"{WEBHOOK_URL}?source=twilio&source=evil"
        params = [("Body", "INFO"), ("From", FICTIONAL_FROM)]
        sig = _twilio_form_sig(SMS_SECRET_BYTES, dup_query_url, params)
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                dup_query_url,
                urlencode(params).encode("utf-8"),
                sig,
                content_type=FORM_CT,
                allow_form=True,
            )
        )

    def test_empty_secret_rejected_cleanly(self):
        params = [("Body", "INFO"), ("From", FICTIONAL_FROM)]
        sig = _twilio_form_sig(b"", WEBHOOK_URL, params)
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                b"",
                WEBHOOK_URL,
                urlencode(params).encode("utf-8"),
                sig,
                content_type=FORM_CT,
                allow_form=True,
            )
        )


class TwilioWebhookPublicEntryAndPositiveControlsTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def test_lawful_unique_key_form_webhooks_accepted(self):
        # Unique keys including blank value (FromCity=), UTF-8 characters, and query param
        url_with_query = f"{WEBHOOK_URL}?source=twilio"
        params = [
            ("To", FICTIONAL_TO),
            ("From", FICTIONAL_FROM),
            ("FromCity", ""),
            ("Body", "¡Ayuda! Está roto"),
        ]
        body = urlencode(params).encode("utf-8")
        sig = _twilio_form_sig(SMS_SECRET_BYTES, url_with_query, params)
        self.assertTrue(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                url_with_query,
                body,
                sig,
                content_type=f"{FORM_CT}; charset=utf-8",
                allow_form=True,
            )
        )

        # Lawful empty form body
        empty_sig = _twilio_form_sig(SMS_SECRET_BYTES, WEBHOOK_URL, [])
        self.assertTrue(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET_BYTES,
                WEBHOOK_URL,
                b"",
                empty_sig,
                content_type=FORM_CT,
                allow_form=True,
            )
        )

    def test_lawful_json_webhooks_including_valid_ipv6_host_accepted(self):
        raw_json = json.dumps(
            {"from_number": FICTIONAL_FROM, "body": "INFO"}
        ).encode("utf-8")
        for base_url in (
            WEBHOOK_URL,
            f"{WEBHOOK_URL}?source=twilio",
            "http://[::1]:8000/webhooks/sms/inbound",
        ):
            full_url, sig = _twilio_json_url_and_sig(
                SMS_SECRET_BYTES, base_url, raw_json
            )
            with self.subTest(base_url=base_url):
                self.assertTrue(
                    webhook_auth.verify_twilio_signature(
                        SMS_SECRET_BYTES,
                        full_url,
                        raw_json,
                        sig,
                        content_type="application/json",
                        allow_form=False,
                    )
                )

    def test_public_endpoint_non_utf8_query_string_and_duplicate_query_refused_403(self):
        raw_json = json.dumps(
            {"from_number": FICTIONAL_FROM, "body": "INFO"}
        ).encode("utf-8")
        body_sha = hashlib.sha256(raw_json).hexdigest()

        # 1. Raw ASGI non-UTF-8 query_string -> clean 403, never uncaught 500
        for env in (
            {"SPINE_SMS_WEBHOOK_SECRET": SMS_SECRET},
            {
                "SPINE_SMS_WEBHOOK_SECRET": SMS_SECRET,
                "SPINE_SMS_WEBHOOK_URL": WEBHOOK_URL,
            },
        ):
            with self.subTest(env_keys=sorted(env)):
                with _clean_webhook_env(**env):
                    status, resp_body = _raw_asgi_post(
                        "/webhooks/sms/inbound",
                        b"bodySHA256=\xff",
                        raw_json,
                        [
                            (b"host", b"testserver"),
                            (b"content-type", b"application/json"),
                            (b"x-twilio-signature", b"AAAA"),
                        ],
                    )
                self.assertEqual(status, 403, resp_body)
                self.assertEqual(
                    json.loads(resp_body),
                    {"detail": "Invalid webhook signature."},
                )

        # 2. Duplicate query param on public endpoint -> 403; unique query param -> 200
        dup_path = f"/webhooks/sms/inbound?source=twilio&source=evil&bodySHA256={body_sha}"
        dup_full = f"http://testserver{dup_path}"
        dup_sig = base64.b64encode(
            hmac.new(
                SMS_SECRET_BYTES, dup_full.encode("utf-8"), hashlib.sha1
            ).digest()
        ).decode("ascii")

        ok_full, ok_sig = _twilio_json_url_and_sig(
            SMS_SECRET_BYTES,
            "http://testserver/webhooks/sms/inbound?source=twilio",
            raw_json,
        )
        ok_path = ok_full.removeprefix("http://testserver")

        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            r_dup = self.client.post(
                dup_path,
                content=raw_json,
                headers={
                    "content-type": "application/json",
                    "X-Twilio-Signature": dup_sig,
                },
            )
            r_ok = self.client.post(
                ok_path,
                content=raw_json,
                headers={
                    "content-type": "application/json",
                    "X-Twilio-Signature": ok_sig,
                },
            )

        self.assertEqual(r_dup.status_code, 403, r_dup.text)
        self.assertEqual(r_dup.json(), {"detail": "Invalid webhook signature."})
        self.assertEqual(r_ok.status_code, 200, r_ok.text)
        self.assertEqual(r_ok.json()["disposition"], "help")


if __name__ == "__main__":
    unittest.main()
