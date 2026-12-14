"""Issue #2593 zero-DB witnesses: fail-closed validation in router & provider.

Drives the public entry points in `packages.spine.understand.router` and
`packages.spine.understand.provider` (plus `packages.spine.worker` boot gates)
completely offline with fake cursors, patched `stream_call`, and exact-type
subclass attacks (`EvilStr`, `EvilInt`, `EvilFloat`, `EvilDecimal`, `bool`):

  1. `route_in_force`, `build_call`, `make_anthropic_call`, and
     `make_openai_compat_call` reject blank, whitespace-only, invisible-only,
     NUL/CR/LF/control-containing, `None`, non-`str`, and `str`-subclass
     `model` / `model_id` / `model_version` values fail-closed with
     `ValueError` (and `route_in_force` rejects `str`-subclass `provider`
     with `UnknownProvider` and malformed `step` before querying).
  2. `make_anthropic_call` and `make_openai_compat_call` (and `build_call`
     for env values) reject blank, whitespace-only, invisible-only,
     NUL/CR/LF/control-containing, `None`, non-`str`, and `str`-subclass
     `api_key` values with `ValueError` without echoing the secret value.
  3. `build_call`, `make_anthropic_call`, and `make_openai_compat_call`
     reject `port` outside exact `int` `1..65535` (including `False`, `True`,
     `0`, `-1`, `65536`, `99999`, `EvilInt`), reject non-exact-`bool` `tls`
     (including `"false"`, `0`, `1`, `None`), and reject invalid
     `reasoning_effort` (including `NaN`, `Inf`, `""`, `"   "`, `123`,
     `EvilStr`, whitespace/control/CR/LF/NUL/non-ASCII) on both wires.
  4. Sibling validation holes: `provider` / `host` / `path` subclass or
     injection values, `price_in_force` malformed keys / subclass prices, and
     timeout subclasses (`EvilFloat`, `EvilInt`) fail closed with `ValueError`.
"""
from __future__ import annotations

from decimal import Decimal
import json
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.understand import provider as prov  # noqa: E402
from packages.spine.understand.provider import (  # noqa: E402
    make_anthropic_call,
    make_openai_compat_call,
)
from packages.spine.understand.router import (  # noqa: E402
    PROVIDERS,
    NoRatifiedRoute,
    Route,
    UnknownProvider,
    UnpricedPair,
    build_call,
    price_in_force,
    route_in_force,
)


class EvilStr(str):
    """A `str` subclass used to verify exact `type(v) is str` enforcement."""


class EvilInt(int):
    """An `int` subclass used to verify exact `type(v) is int` enforcement."""


class EvilFloat(float):
    """A `float` subclass used to verify exact numeric type enforcement."""


class EvilDecimal(Decimal):
    """A `Decimal` subclass used to verify exact price type enforcement."""


INVALID_MODEL_VALUES = (
    ("empty", ""),
    ("spaces", "   "),
    ("tabs_newlines", "\t\n"),
    ("zwsp", "\u200b"),
    ("zwj", "\u200d"),
    ("bom", "\ufeff"),
    ("ideographic_space", "\u3000"),
    ("none", None),
    ("int", 123),
    ("bool_true", True),
    ("bytes", b"fictional-model"),
    ("evil_str", EvilStr("fictional-model")),
    ("nul", "fictional\x00model"),
    ("cr", "fictional\rmodel"),
    ("lf", "fictional\nmodel"),
    ("crlf_header", "fictional\r\nX-Injected: 1"),
    ("tab_inside", "fictional\tmodel"),
    ("del_char", "fictional\x7fmodel"),
    ("esc_char", "fictional\x1bmodel"),
    ("line_sep", "fictional\u2028model"),
    ("para_sep", "fictional\u2029model"),
    ("c1_nel", "fictional\x85model"),
    ("c1_csi", "fictional\x9bmodel"),
    ("bidi_lre", "fictional\u202amodel"),
    ("bidi_rlo", "fictional\u202emodel"),
    ("bidi_lri", "fictional\u2066model"),
    ("bidi_pdi", "fictional\u2069model"),
    ("surrogate_high", "fictional\ud800model"),
    ("surrogate_low", "fictional\udfffmodel"),
    ("leading_space", " fictional-model"),
    ("trailing_space", "fictional-model "),
)

INVALID_API_KEYS = (
    ("empty", ""),
    ("spaces", "   "),
    ("tabs_newlines", "\t\r\n"),
    ("zwsp", "\u200b"),
    ("zwj", "\u200d"),
    ("bom", "\ufeff"),
    ("ideographic_space", "\u3000"),
    ("none", None),
    ("int", 123),
    ("bool_true", True),
    ("bytes", b"sk-fake-key"),
    ("evil_str", EvilStr("sk-fake-key")),
    ("leading_space", " sk-fake-key"),
    ("trailing_space", "sk-fake-key "),
    ("inner_space", "sk fake key"),
    ("trailing_lf", "sk-fake-key\n"),
    ("trailing_cr", "sk-fake-key\r"),
    ("embedded_crlf", "sk-fake-key\r\nX-Injected: 1"),
    ("embedded_nul", "sk-fake-key\x00tail"),
    ("embedded_tab", "sk-fake-key\ttail"),
    ("del_char", "sk-fake-key\x7f"),
    ("embedded_zwsp", "sk-fake-key\u200btail"),
    ("non_ascii", "sk-fake-k\u00e9y"),
    ("line_sep", "sk-fake-key\u2028tail"),
    ("para_sep", "sk-fake-key\u2029tail"),
)

INVALID_PORTS = (
    ("bool_false", False),
    ("bool_true", True),
    ("zero", 0),
    ("neg_one", -1),
    ("neg_port", -443),
    ("too_high_boundary", 65536),
    ("too_high_large", 99999),
    ("float_whole", 443.0),
    ("float_nan", float("nan")),
    ("str_num", "443"),
    ("evil_int", EvilInt(443)),
)

INVALID_TLS = (
    ("str_false", "false"),
    ("str_true", "true"),
    ("empty_str", ""),
    ("int_zero", 0),
    ("int_one", 1),
    ("none", None),
    ("evil_int", EvilInt(1)),
    ("list", []),
    ("dict", {}),
)

INVALID_REASONING_EFFORT = (
    ("float_nan", float("nan")),
    ("float_pos_inf", float("inf")),
    ("float_neg_inf", float("-inf")),
    ("empty", ""),
    ("spaces", "   "),
    ("tab", "\t"),
    ("zwsp", "\u200b"),
    ("bom", "\ufeff"),
    ("int", 123),
    ("bool_true", True),
    ("bool_false", False),
    ("evil_str", EvilStr("medium")),
    ("leading_space", " medium"),
    ("trailing_space", "medium "),
    ("inner_space", "med ium"),
    ("nul", "medium\x00"),
    ("lf", "medium\n"),
    ("cr", "medium\r"),
    ("crlf", "medium\r\nX-Evil: 1"),
    ("esc", "medium\x1b"),
    ("del_char", "medium\x7f"),
    ("non_ascii", "m\u00e9dium"),
)

INVALID_HOSTS = (
    ("empty", ""),
    ("spaces", "   "),
    ("zwsp", "\u200b"),
    ("none", None),
    ("int", 123),
    ("evil_str", EvilStr("127.0.0.1")),
    ("crlf", "provider.example.edu\r\nX-Evil: 1"),
    ("nul", "provider.example.edu\x00"),
    ("space_inside", "provider.example.edu evil"),
    ("url_scheme", "https://provider.example.edu"),
    ("path_slash", "provider.example.edu/v1"),
    ("userinfo_at", "evil.example.org@provider.example.edu"),
    ("query", "provider.example.edu?x=1"),
    ("fragment", "provider.example.edu#x"),
)

INVALID_PATHS = (
    ("empty", ""),
    ("spaces", "   "),
    ("zwsp", "\u200b"),
    ("missing_leading_slash", "v1/chat/completions"),
    ("none", None),
    ("int", 123),
    ("evil_str", EvilStr("/v1/chat/completions")),
    ("crlf_smuggle", "/v1/chat\r\nHost: evil.example.org"),
    ("space_smuggle", "/v1/chat HTTP/1.1"),
    ("nul", "/v1/chat\x00"),
    ("non_ascii", "/v1/ch\u00e4t"),
)


class _FakeCursor:
    def __init__(self, handler):
        self._handler = handler
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._row = self._handler(sql, params)

    def fetchone(self):
        return self._row


class _FakeConn:
    def __init__(self, handler):
        self._handler = handler

    def cursor(self):
        return _FakeCursor(self._handler)


class RouteInForceValidationTest(unittest.TestCase):
    """Defect 1 & siblings on `router.route_in_force` and `price_in_force`."""

    def test_route_in_force_rejects_invalid_model_id_and_model_version(self):
        for field_idx, field_name in ((1, "model_id"), (2, "model_version")):
            for label, bad in INVALID_MODEL_VALUES:
                row = ["fireworks", "accounts/fireworks/routers/kimi-k3-us", "kimi-k3-us"]
                row[field_idx] = bad
                conn = _FakeConn(lambda _sql, _params, r=tuple(row): r)
                with self.subTest(field=field_name, case=label):
                    with self.assertRaises(ValueError) as caught:
                        route_in_force(conn, step=None)
                    self.assertNotIsInstance(caught.exception, NoRatifiedRoute)
                    self.assertIn(field_name, str(caught.exception))

    def test_route_in_force_rejects_evil_str_and_non_str_provider(self):
        for label, bad_provider in (
            ("evil_str_fireworks", EvilStr("fireworks")),
            ("evil_str_anthropic", EvilStr("anthropic")),
            ("none", None),
            ("empty", ""),
            ("unknown", "openrouter"),
        ):
            conn = _FakeConn(
                lambda _sql, _params, p=bad_provider: (p, "fictional-model", "v1")
            )
            with self.subTest(case=label):
                with self.assertRaises(UnknownProvider):
                    route_in_force(conn, step=None)

    def test_route_in_force_rejects_invalid_step_before_querying_db(self):
        def tripwire(sql, params):
            raise AssertionError(
                f"route_in_force must reject bad step before querying DB: {sql}"
            )

        conn = _FakeConn(tripwire)
        for label, bad_step in INVALID_MODEL_VALUES:
            if bad_step is None:
                continue  # step=None is the documented wildcard
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    route_in_force(conn, step=bad_step)

    def test_route_in_force_positive_controls_and_worker_boot_gate(self):
        conn = _FakeConn(
            lambda _sql, _params: (
                "fireworks",
                "accounts/fireworks/routers/kimi-k3-us",
                "kimi-k3-us",
            )
        )
        expected = Route(
            "fireworks",
            "accounts/fireworks/routers/kimi-k3-us",
            "kimi-k3-us",
        )
        self.assertEqual(route_in_force(conn, step=None), expected)
        self.assertEqual(route_in_force(conn, step="u1"), expected)

        # Worker boot gates must fail closed (ValueError) if a corrupted route
        # row carries a blank/NUL/CR-LF/None model_id or model_version.
        window = lambda _now: "business_hours"  # noqa: E731
        for bad_pair in (
            ("", "v1"),
            ("   ", "v1"),
            ("m\x00x", "v1"),
            ("m\r\nx", "v1"),
            (None, "v1"),
            ("fictional-model", ""),
            ("fictional-model", "   "),
            ("fictional-model", "v\x001"),
            ("fictional-model", None),
        ):
            def handler(sql, _params, pair=bad_pair):
                if "spine.releases" in sql:
                    return ("issue-taxonomy/v0",)
                if "spine.ai_model_routing" in sql:
                    return ("fireworks", pair[0], pair[1])
                if "spine.ai_model_prices" in sql:
                    return (Decimal("3.00"), Decimal("0.30"), Decimal("15.00"))
                raise AssertionError(f"unexpected query: {sql}")

            w_conn = _FakeConn(handler)
            with mock.patch.dict(
                os.environ,
                {
                    PROVIDERS["fireworks"].key_env: "fw-test-fake-key-000000",
                    "SPINE_DATABASE_URL": "postgresql://fictional/unused",
                },
            ), mock.patch.object(worker, "durable_health", return_value=object()):
                with self.subTest(pair=bad_pair, entry="understanding_gaps"):
                    with self.assertRaises(ValueError):
                        worker.understanding_gaps(w_conn, window_at=window)
                with self.subTest(pair=bad_pair, entry="assemble_understanding"):
                    with self.assertRaises(ValueError):
                        worker.assemble_understanding(
                            w_conn, window_at=window, host="127.0.0.1", port=1
                        )

    def test_price_in_force_rejects_malformed_keys_before_db_and_subclass_prices(self):
        def tripwire(sql, params):
            raise AssertionError(
                f"price_in_force must validate keys before querying DB: {sql}"
            )

        conn_trip = _FakeConn(tripwire)
        for label, bad in INVALID_MODEL_VALUES:
            with self.subTest(param="provider", case=label):
                with self.assertRaises(ValueError):
                    price_in_force(conn_trip, bad, "fictional-model")
            with self.subTest(param="model_id", case=label):
                with self.assertRaises(ValueError):
                    price_in_force(conn_trip, "fireworks", bad)

        for label, bad_num in (
            ("evil_int", EvilInt(3)),
            ("evil_float", EvilFloat(3.0)),
            ("evil_decimal", EvilDecimal("3.00")),
        ):
            conn_sub = _FakeConn(
                lambda _sql, _params, b=bad_num: (b, Decimal("0.30"), Decimal("15.00"))
            )
            with self.subTest(price_subclass=label):
                with self.assertRaises(ValueError):
                    price_in_force(conn_sub, "fireworks", "fictional-model")

        # Positive controls still hold.
        conn_ok = _FakeConn(
            lambda _sql, _params: (Decimal("3.00"), Decimal("0.30"), Decimal("15.00"))
        )
        self.assertEqual(
            price_in_force(conn_ok, "fireworks", "fictional-model"),
            (3.0, 0.3, 15.0),
        )
        conn_missing = _FakeConn(lambda _sql, _params: None)
        with self.assertRaises(UnpricedPair):
            price_in_force(conn_missing, "fireworks", "unpriced-model")


class ProviderFactoriesValidationTest(unittest.TestCase):
    """Defects 1, 2, 3 & siblings on `make_anthropic_call` and `make_openai_compat_call`."""

    def test_both_factories_reject_invalid_model(self):
        for label, bad_model in INVALID_MODEL_VALUES:
            with self.subTest(factory="anthropic", case=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model=bad_model,
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
            with self.subTest(factory="openai_compat", case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model=bad_model,
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )

    def test_both_factories_reject_invalid_api_key_without_echoing_secret(self):
        for label, bad_key in INVALID_API_KEYS:
            with self.subTest(factory="anthropic", case=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key=bad_key,
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
            with self.subTest(factory="openai_compat", case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key=bad_key,
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )

        # Secret non-leak witness: error messages must NEVER contain the key value.
        sentinel = "fictional-secret-never-echo-xyz"
        for bad_secret in (f"{sentinel}\r\nX-Evil: 1", f"{sentinel}\x00", EvilStr(sentinel)):
            with self.subTest(factory="anthropic", secret=type(bad_secret).__name__):
                with self.assertRaises(ValueError) as ctx:
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key=bad_secret,
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
                self.assertNotIn(sentinel, str(ctx.exception))
            with self.subTest(factory="openai_compat", secret=type(bad_secret).__name__):
                with self.assertRaises(ValueError) as ctx:
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key=bad_secret,
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
                self.assertNotIn(sentinel, str(ctx.exception))

    def test_both_factories_reject_invalid_port_and_tls(self):
        for label, bad_port in (*INVALID_PORTS, ("none", None)):
            with self.subTest(factory="anthropic", port_case=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=bad_port,
                        tls=False,
                    )
            with self.subTest(factory="openai_compat", port_case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=bad_port,
                        tls=False,
                    )

        for label, bad_tls in INVALID_TLS:
            with self.subTest(factory="anthropic", tls_case=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=443,
                        tls=bad_tls,
                    )
            with self.subTest(factory="openai_compat", tls_case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=443,
                        tls=bad_tls,
                    )

    def test_openai_factory_rejects_invalid_reasoning_effort_and_accepts_valid_tokens(self):
        for label, bad_effort in INVALID_REASONING_EFFORT:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=443,
                        tls=False,
                        reasoning_effort=bad_effort,
                    )

        for valid_effort in (None, "minimal", "low", "medium", "high", "none"):
            captured = {}

            def fake_stream_call(**kwargs):
                captured.update(kwargs)
                return {
                    "events": [
                        json.dumps(
                            {
                                "choices": [{"delta": {"content": '{"ok": true}'}}],
                                "usage": {"prompt_tokens": 2, "completion_tokens": 3},
                            }
                        )
                    ]
                }

            with self.subTest(valid_effort=valid_effort), mock.patch.object(
                prov, "stream_call", side_effect=fake_stream_call
            ):
                call = make_openai_compat_call(
                    model="fictional-kimi",
                    api_key="fw-test-fake-key-000000",
                    first_progress_seconds=4.0,
                    hard_timeout_seconds=30.0,
                    max_completion_tokens=256,
                    host="127.0.0.1",
                    port=65535,
                    tls=False,
                    reasoning_effort=valid_effort,
                )
                result = call("u1", "hello", lambda: None)
                self.assertEqual(result.output, {"ok": True})
                self.assertIs(captured["tls"], False)
                self.assertEqual(captured["port"], 65535)
                if valid_effort is None:
                    self.assertNotIn("reasoning_effort", captured["body"])
                else:
                    self.assertEqual(captured["body"]["reasoning_effort"], valid_effort)

    def test_both_factories_reject_invalid_host_path_and_timeout_subclasses(self):
        for label, bad_host in INVALID_HOSTS:
            with self.subTest(factory="anthropic", host_case=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host=bad_host,
                        port=443,
                        tls=True,
                    )
            with self.subTest(factory="openai_compat", host_case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host=bad_host,
                        port=443,
                        tls=True,
                    )

        for label, bad_path in INVALID_PATHS:
            with self.subTest(path_case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=443,
                        path=bad_path,
                        tls=False,
                    )

        for label, bad_num in (("evil_float", EvilFloat(4.0)), ("evil_int", EvilInt(4))):
            with self.subTest(factory="anthropic", timeout_sub=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=bad_num,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
            with self.subTest(factory="openai_compat", timeout_sub=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=bad_num,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )


class BuildCallValidationTest(unittest.TestCase):
    """Defects 1, 2, 3 & siblings on `router.build_call` across both wires."""

    ENV = {
        PROVIDERS["anthropic"].key_env: "sk-test-fake-key-000000",
        PROVIDERS["fireworks"].key_env: "fw-test-fake-key-000000",
        PROVIDERS["moonshot"].key_env: "ms-test-fake-key-000000",
    }

    def test_build_call_rejects_invalid_provider_and_host_subclasses(self):
        with mock.patch.dict(os.environ, self.ENV):
            for label, bad_provider in (
                ("evil_str_fireworks", EvilStr("fireworks")),
                ("evil_str_anthropic", EvilStr("anthropic")),
                ("none", None),
                ("int", 123),
                ("unhashable_list", ["fireworks"]),
                ("empty", ""),
                ("unknown", "openrouter"),
            ):
                with self.subTest(provider_case=label):
                    with self.assertRaises(ValueError):
                        build_call(
                            provider=bad_provider,
                            model="fictional-model",
                            first_progress_seconds=4.0,
                            hard_timeout_seconds=30.0,
                            max_tokens=256,
                            host="127.0.0.1",
                            port=1,
                            tls=False,
                        )

            for label, bad_host in (
                ("evil_str_loopback_ip", EvilStr("127.0.0.1")),
                ("evil_str_localhost", EvilStr("localhost")),
                ("empty", ""),
                ("spaces", "   "),
                ("non_loopback", "provider.example.edu"),
                ("crlf_loopback", "127.0.0.1\r\n"),
                ("int", 127),
            ):
                with self.subTest(host_case=label):
                    with self.assertRaises(ValueError):
                        build_call(
                            provider="fireworks",
                            model="fictional-model",
                            first_progress_seconds=4.0,
                            hard_timeout_seconds=30.0,
                            max_tokens=256,
                            host=bad_host,
                            port=1,
                            tls=False,
                        )

    def test_build_call_rejects_invalid_model_port_tls_and_reasoning_on_both_wires(self):
        with mock.patch.dict(os.environ, self.ENV):
            for provider_name in ("anthropic", "fireworks"):
                for label, bad_model in INVALID_MODEL_VALUES:
                    with self.subTest(provider=provider_name, param="model", case=label):
                        with self.assertRaises(ValueError):
                            build_call(
                                provider=provider_name,
                                model=bad_model,
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=30.0,
                                max_tokens=256,
                                host="127.0.0.1",
                                port=1,
                                tls=False,
                            )
                for label, bad_port in INVALID_PORTS:
                    with self.subTest(provider=provider_name, param="port", case=label):
                        with self.assertRaises(ValueError):
                            build_call(
                                provider=provider_name,
                                model="fictional-model",
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=30.0,
                                max_tokens=256,
                                host="127.0.0.1",
                                port=bad_port,
                                tls=False,
                            )
                for label, bad_tls in INVALID_TLS:
                    with self.subTest(provider=provider_name, param="tls", case=label):
                        with self.assertRaises(ValueError):
                            build_call(
                                provider=provider_name,
                                model="fictional-model",
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=30.0,
                                max_tokens=256,
                                host="127.0.0.1",
                                port=1,
                                tls=bad_tls,
                            )
                for label, bad_effort in INVALID_REASONING_EFFORT:
                    with self.subTest(
                        provider=provider_name,
                        param="reasoning_effort",
                        case=label,
                    ):
                        with self.assertRaises(ValueError):
                            build_call(
                                provider=provider_name,
                                model="fictional-model",
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=30.0,
                                max_tokens=256,
                                host="127.0.0.1",
                                port=1,
                                tls=False,
                                reasoning_effort=bad_effort,
                            )

                # Positive control: both wires accept valid reasoning_effort="medium"
                # (required by worker.assemble_understanding) and port=None default.
                built = build_call(
                    provider=provider_name,
                    model="accounts/fireworks/routers/kimi-k3-us",
                    first_progress_seconds=4.0,
                    hard_timeout_seconds=30.0,
                    max_tokens=256,
                    host="127.0.0.1",
                    port=None,
                    tls=False,
                    reasoning_effort="medium",
                )
                self.assertTrue(callable(built))

    def test_build_call_rejects_whitespace_invisible_and_embedded_control_env_keys(self):
        sentinel = "fictional-env-secret-never-echo"
        for provider_name in ("anthropic", "fireworks"):
            env_var = PROVIDERS[provider_name].key_env
            for label, bad_env in (
                ("empty", ""),
                ("spaces", "   "),
                ("tabs_newlines", "\t\r\n"),
                ("zwsp", "\u200b"),
                ("bom", "\ufeff"),
                ("embedded_crlf", f"{sentinel}\r\nX-Evil: 1"),
                ("embedded_lf", f"{sentinel}\nsecond-line"),
                ("embedded_tab", f"{sentinel}\ttail"),
                ("line_sep", f"{sentinel}\u2028tail"),
            ):
                with self.subTest(provider=provider_name, env_case=label):
                    with mock.patch.dict(os.environ, {env_var: bad_env}):
                        with self.assertRaises(ValueError) as ctx:
                            build_call(
                                provider=provider_name,
                                model="fictional-model",
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=30.0,
                                max_tokens=256,
                                host="127.0.0.1",
                                port=1,
                                tls=False,
                            )
                        self.assertNotIn(sentinel, str(ctx.exception))

            # Positive control: trailing newline in env var is still trimmed cleanly.
            with self.subTest(provider=provider_name, env_case="trailing_lf_trimmed"):
                with mock.patch.dict(os.environ, {env_var: "sk-fake-trimmed\n"}):
                    call = build_call(
                        provider=provider_name,
                        model="fictional-model",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
                    self.assertTrue(callable(call))

    def test_build_call_validates_fields_even_without_api_key(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(PROVIDERS["fireworks"].key_env, None)
            cases = (
                ("model", dict(model="   ")),
                ("port", dict(port=False)),
                ("tls", dict(tls="false")),
                ("reasoning_effort", dict(reasoning_effort=float("nan"))),
            )
            for field_name, override in cases:
                kw = dict(
                    provider="fireworks",
                    model="fictional-model",
                    first_progress_seconds=4.0,
                    hard_timeout_seconds=30.0,
                    max_tokens=256,
                    host="127.0.0.1",
                    port=1,
                    tls=False,
                )
                kw.update(override)
                with self.subTest(field=field_name):
                    with self.assertRaises(ValueError) as ctx:
                        build_call(**kw)
                    self.assertIn(field_name, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
