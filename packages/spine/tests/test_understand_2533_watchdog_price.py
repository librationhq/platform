"""Issue #2533 zero-DB witnesses: watchdog/timeout/max_tokens & non-finite prices.

Drives the public entry points in `packages.spine.understand.client` and
`packages.spine.understand.router` (plus `packages.spine.worker`'s boot-time
pricing gate) completely offline with injected clocks and fake sockets/cursors:

  1. `_Watchdog`, `stream_call`, `_socket_timeout`, and `router.build_call`
     reject `NaN`, `+inf`, `-inf`, `<= 0` (except `_socket_timeout(0.0, 0.0)`
     which preserves the existing connect clamp test), `bool`, non-numeric
     types, and huge ints that overflow float, failing closed with `ValueError`
     before opening any socket or starting any watchdog thread.
  2. `router.build_call` rejects non-positive or non-`int` `max_tokens`
     (`type(max_tokens) is int and max_tokens > 0`), including `bool`, `float`,
     `Decimal`, `str`, `None`, and `int` subclasses.
  3. `router.price_in_force` rejects `NaN`, `sNaN`, `Infinity`, `-Infinity`,
     overflowing `Decimal('1e400')`, negative values (including underflowing
     `Decimal('-1e-400')`), `bool`, `None`, and strings in EVERY price column
     with `ValueError` — so `worker.understanding_gaps` and
     `worker.assemble_understanding` refuse fail-closed rather than booting on
     a corrupted price row.
"""
from __future__ import annotations

from decimal import Decimal
import http.client
import math
import os
import pathlib
import socket
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.understand.client import (  # noqa: E402
    ANTHROPIC,
    _Watchdog,
    _socket_timeout,
    stream_call,
)
from packages.spine.understand.provider import (  # noqa: E402
    make_anthropic_call,
    make_openai_compat_call,
)
from packages.spine.understand.router import (  # noqa: E402
    PROVIDERS,
    UnpricedPair,
    build_call,
    price_in_force,
)


class _SubInt(int):
    """An `int` subclass — must be rejected by `type(max_tokens) is int`."""


INVALID_POSITIVE_TIMEOUTS = (
    ("nan", float("nan")),
    ("pos_inf", float("inf")),
    ("neg_inf", float("-inf")),
    ("zero_int", 0),
    ("zero_float", 0.0),
    ("neg_zero", -0.0),
    ("neg_int", -1),
    ("neg_float", -0.5),
    ("bool_true", True),
    ("bool_false", False),
    ("str_num", "5"),
    ("none", None),
    ("decimal", Decimal("5")),
    ("overflow_int", 10**400),
    ("above_cap", 1_000_000_000.1),
    ("pytime_overflow", 9_223_372_032.0),
    ("max_float", 1e308),
)

INVALID_SOCKET_TIMEOUTS = tuple(
    (label, val)
    for label, val in INVALID_POSITIVE_TIMEOUTS
    if label not in ("zero_int", "zero_float", "neg_zero")
)

INVALID_MAX_TOKENS = (
    ("zero", 0),
    ("neg_one", -1),
    ("neg_large", -1024),
    ("bool_true", True),
    ("bool_false", False),
    ("float_whole", 10.0),
    ("float_frac", 10.5),
    ("float_nan", float("nan")),
    ("float_inf", float("inf")),
    ("float_neg_inf", float("-inf")),
    ("str_num", "100"),
    ("none", None),
    ("decimal", Decimal("100")),
    ("int_subclass", _SubInt(100)),
)

INVALID_PRICES = (
    ("decimal_nan", Decimal("NaN")),
    ("decimal_snan", Decimal("sNaN")),
    ("decimal_inf", Decimal("Infinity")),
    ("decimal_neg_inf", Decimal("-Infinity")),
    ("decimal_neg_one", Decimal("-1")),
    ("decimal_neg_frac", Decimal("-0.01")),
    ("decimal_neg_underflow", Decimal("-1e-400")),
    ("decimal_pos_overflow", Decimal("1e400")),
    ("float_nan", float("nan")),
    ("float_inf", float("inf")),
    ("float_neg_inf", float("-inf")),
    ("neg_int", -1),
    ("neg_float", -0.01),
    ("bool_true", True),
    ("bool_false", False),
    ("none", None),
    ("str_num", "3.0"),
)

PRICE_COLUMNS = (
    "usd_per_mtok_in",
    "usd_per_mtok_cached_in",
    "usd_per_mtok_out",
)


class _FakeSocket:
    def __init__(self):
        self.shutdowns: list[int] = []

    def shutdown(self, how: int) -> None:
        self.shutdowns.append(how)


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


class WatchdogAndTimeoutValidationTest(unittest.TestCase):
    """Issue #2533 defect 1: fail-closed timeout & max_tokens validation."""

    def test_watchdog_rejects_every_invalid_first_progress_and_hard_timeout(self):
        sock = _FakeSocket()
        for label, bad in INVALID_POSITIVE_TIMEOUTS:
            with self.subTest(param="first_progress", case=label):
                with self.assertRaises(ValueError):
                    _Watchdog(
                        sock,
                        first_progress=bad,
                        hard_timeout=5.0,
                        clock=lambda: 100.0,
                        started=100.0,
                    )
            with self.subTest(param="hard_timeout", case=label):
                with self.assertRaises(ValueError):
                    _Watchdog(
                        sock,
                        first_progress=1.0,
                        hard_timeout=bad,
                        clock=lambda: 100.0,
                        started=100.0,
                    )
        self.assertEqual(sock.shutdowns, [])

    def test_watchdog_rejects_non_finite_or_non_numeric_started_clock(self):
        sock = _FakeSocket()
        for label, bad in (
            ("nan", float("nan")),
            ("pos_inf", float("inf")),
            ("neg_inf", float("-inf")),
            ("bool_true", True),
            ("str", "100"),
            ("overflow_int", 10**400),
        ):
            with self.subTest(via="started", case=label):
                with self.assertRaises(ValueError):
                    _Watchdog(
                        sock,
                        first_progress=1.0,
                        hard_timeout=5.0,
                        clock=lambda: 100.0,
                        started=bad,
                    )
            with self.subTest(via="clock_return", case=label):
                with self.assertRaises(ValueError):
                    _Watchdog(
                        sock,
                        first_progress=1.0,
                        hard_timeout=5.0,
                        clock=lambda b=bad: b,
                    )

    def test_watchdog_fails_closed_if_clock_becomes_non_finite_during_watch_or_progress(self):
        for label, bad_now in (
            ("nan", float("nan")),
            ("pos_inf", float("inf")),
            ("neg_inf", float("-inf")),
            ("none", None),
            ("str", "bad"),
            ("bool_true", True),
            ("bool_false", False),
            ("overflow_int", 10**400),
        ):
            with self.subTest(bad_clock=label):
                sock = _FakeSocket()
                now = [100.0]
                dog = _Watchdog(
                    sock,
                    first_progress=4.0,
                    hard_timeout=30.0,
                    clock=lambda n=now: n[0],
                    started=100.0,
                )
                now[0] = bad_now
                with self.assertRaises(ValueError):
                    dog.progressed()
                # A bad/non-finite clock reading during _watch must fail closed
                # immediately without waiting or raising an unhandled exception.
                def _forbid_wait(timeout):
                    raise AssertionError(
                        f"_watch must fail closed on bad clock, not wait {timeout!r}s"
                    )

                dog._stop.wait = _forbid_wait
                dog._watch()
                self.assertEqual(dog.cause, "first_progress")
                self.assertEqual(sock.shutdowns, [socket.SHUT_RDWR])

    def test_watchdog_positive_controls_with_injected_clock(self):
        # (a) First-progress fires cleanly when clock reaches started + first_progress.
        sock_a = _FakeSocket()
        now_a = [100.0]
        dog_a = _Watchdog(
            sock_a,
            first_progress=4.0,
            hard_timeout=30.0,
            clock=lambda: now_a[0],
            started=100.0,
        )
        self.assertEqual(dog_a._deadline(), (104.0, "first_progress"))
        now_a[0] = 104.0
        dog_a._watch()
        self.assertEqual(dog_a.cause, "first_progress")
        self.assertEqual(sock_a.shutdowns, [socket.SHUT_RDWR])

        # (b) Progress resets liveness, and hard_timeout still caps total duration.
        sock_b = _FakeSocket()
        now_b = [100.0]
        dog_b = _Watchdog(
            sock_b,
            first_progress=4,
            hard_timeout=10,
            clock=lambda: now_b[0],
            started=100.0,
        )
        now_b[0] = 103.0
        dog_b.progressed()
        self.assertEqual(dog_b._deadline(), (107.0, "first_progress"))
        now_b[0] = 108.0
        dog_b.progressed()
        self.assertEqual(dog_b._deadline(), (110.0, "hard_timeout"))
        now_b[0] = 110.0
        dog_b._watch()
        self.assertEqual(dog_b.cause, "hard_timeout")
        self.assertEqual(sock_b.shutdowns, [socket.SHUT_RDWR])

    def test_socket_timeout_rejects_non_finite_negative_and_non_numeric_values(self):
        for label, bad in INVALID_SOCKET_TIMEOUTS:
            with self.subTest(param="first_progress", case=label):
                with self.assertRaises(ValueError):
                    _socket_timeout(bad, 5.0)
            with self.subTest(param="hard_timeout", case=label):
                with self.assertRaises(ValueError):
                    _socket_timeout(5.0, bad)
        # Positive controls, including the existing (0.0, 0.0) clamp contract
        # and the exact 1e9 upper bound.
        self.assertEqual(_socket_timeout(0.0, 0.0), 0.05)
        self.assertEqual(_socket_timeout(4.0, 30.0), 4.0)
        self.assertEqual(_socket_timeout(30.0, 4.0), 4.0)
        self.assertEqual(_socket_timeout(2, 10), 2.0)
        self.assertEqual(_socket_timeout(1_000_000_000.0, 1_000_000_000.0), 1_000_000_000.0)

    def test_stream_call_rejects_invalid_timeouts_before_touching_any_socket(self):
        def tripwire(*args, **kwargs):
            raise AssertionError(
                "stream_call must reject invalid timeouts before creating a connection"
            )

        with mock.patch.object(http.client, "HTTPConnection", side_effect=tripwire), \
                mock.patch.object(http.client, "HTTPSConnection", side_effect=tripwire):
            for tls in (False, True):
                for label, bad in INVALID_POSITIVE_TIMEOUTS:
                    with self.subTest(tls=tls, param="first_progress_seconds", case=label):
                        with self.assertRaises(ValueError):
                            stream_call(
                                host="127.0.0.1",
                                port=1,
                                path="/v1/messages",
                                headers={},
                                body={},
                                on_progress=lambda: None,
                                first_progress_seconds=bad,
                                hard_timeout_seconds=30.0,
                                adapter=ANTHROPIC,
                                tls=tls,
                            )
                    with self.subTest(tls=tls, param="hard_timeout_seconds", case=label):
                        with self.assertRaises(ValueError):
                            stream_call(
                                host="127.0.0.1",
                                port=1,
                                path="/v1/messages",
                                headers={},
                                body={},
                                on_progress=lambda: None,
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=bad,
                                adapter=ANTHROPIC,
                                tls=tls,
                            )

    def test_stream_call_rejects_non_finite_floats_in_body_before_touching_wire(self):
        def tripwire(*args, **kwargs):
            raise AssertionError(
                "stream_call must reject non-finite JSON body before touching the wire"
            )

        bad_bodies = (
            ("top_nan", {"temperature": float("nan")}),
            ("top_pos_inf", {"temperature": float("inf")}),
            ("top_neg_inf", {"temperature": float("-inf")}),
            ("nested_nan", {"messages": [{"role": "user", "score": float("nan")}]}),
            ("nested_inf", {"meta": {"bounds": [1.0, float("inf")]}}),
        )
        with mock.patch.object(http.client, "HTTPConnection", side_effect=tripwire), \
                mock.patch.object(http.client, "HTTPSConnection", side_effect=tripwire):
            for tls in (False, True):
                for label, bad_body in bad_bodies:
                    with self.subTest(tls=tls, case=label):
                        with self.assertRaises(ValueError):
                            stream_call(
                                host="127.0.0.1",
                                port=1,
                                path="/v1/messages",
                                headers={},
                                body=bad_body,
                                on_progress=lambda: None,
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=30.0,
                                adapter=ANTHROPIC,
                                tls=tls,
                            )

    def test_provider_factories_reject_invalid_timeouts_and_max_tokens_at_construction(self):
        for label, bad in INVALID_POSITIVE_TIMEOUTS:
            with self.subTest(factory="anthropic", param="first_progress_seconds", case=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=bad,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
            with self.subTest(factory="anthropic", param="hard_timeout_seconds", case=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=bad,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
            with self.subTest(factory="openai_compat", param="first_progress_seconds", case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=bad,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
            with self.subTest(factory="openai_compat", param="hard_timeout_seconds", case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=bad,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )

        for label, bad_tokens in INVALID_MAX_TOKENS:
            with self.subTest(factory="anthropic", param="max_tokens", case=label):
                with self.assertRaises(ValueError):
                    make_anthropic_call(
                        model="fictional-claude",
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=bad_tokens,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
            with self.subTest(factory="openai_compat", param="max_completion_tokens", case=label):
                with self.assertRaises(ValueError):
                    make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_completion_tokens=bad_tokens,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )

        # Positive controls: valid factories construct cleanly up to the 1e9 cap.
        self.assertTrue(
            callable(
                make_anthropic_call(
                    model="fictional-claude",
                    api_key="sk-test-fake-key-000000",
                    first_progress_seconds=4,
                    hard_timeout_seconds=1_000_000_000.0,
                    max_tokens=2048,
                    host="127.0.0.1",
                    port=1,
                    tls=False,
                )
            )
        )
        self.assertTrue(
            callable(
                make_openai_compat_call(
                    model="fictional-kimi",
                    api_key="fw-test-fake-key-000000",
                    first_progress_seconds=4,
                    hard_timeout_seconds=1_000_000_000.0,
                    max_completion_tokens=2048,
                    host="127.0.0.1",
                    port=1,
                    tls=False,
                )
            )
        )

    def test_build_call_rejects_invalid_timeouts_and_max_tokens_for_both_wires(self):
        env = {
            PROVIDERS["anthropic"].key_env: "sk-test-fake-key-000000",
            PROVIDERS["fireworks"].key_env: "fw-test-fake-key-000000",
        }
        with mock.patch.dict(os.environ, env):
            for provider_name in ("anthropic", "fireworks"):
                for label, bad in INVALID_POSITIVE_TIMEOUTS:
                    with self.subTest(
                        provider=provider_name,
                        param="first_progress_seconds",
                        case=label,
                    ):
                        with self.assertRaises(ValueError):
                            build_call(
                                provider=provider_name,
                                model="fictional-model",
                                first_progress_seconds=bad,
                                hard_timeout_seconds=30.0,
                                max_tokens=256,
                                host="127.0.0.1",
                                port=1,
                                tls=False,
                            )
                    with self.subTest(
                        provider=provider_name,
                        param="hard_timeout_seconds",
                        case=label,
                    ):
                        with self.assertRaises(ValueError):
                            build_call(
                                provider=provider_name,
                                model="fictional-model",
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=bad,
                                max_tokens=256,
                                host="127.0.0.1",
                                port=1,
                                tls=False,
                            )
                for label, bad_tokens in INVALID_MAX_TOKENS:
                    with self.subTest(
                        provider=provider_name,
                        param="max_tokens",
                        case=label,
                    ):
                        with self.assertRaises(ValueError):
                            build_call(
                                provider=provider_name,
                                model="fictional-model",
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=30.0,
                                max_tokens=bad_tokens,
                                host="127.0.0.1",
                                port=1,
                                tls=False,
                            )

                # Positive control: valid int/float timeouts and positive int max_tokens.
                built = build_call(
                    provider=provider_name,
                    model="fictional-model",
                    first_progress_seconds=4,
                    hard_timeout_seconds=30.0,
                    max_tokens=2048,
                    host="127.0.0.1",
                    port=1,
                    tls=False,
                )
                self.assertTrue(callable(built))

    def test_build_call_validates_timeouts_and_max_tokens_even_without_api_key(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(PROVIDERS["fireworks"].key_env, None)
            with self.assertRaises(ValueError) as ctx_t:
                build_call(
                    provider="fireworks",
                    model="fictional-model",
                    first_progress_seconds=float("nan"),
                    hard_timeout_seconds=30.0,
                    max_tokens=256,
                )
            self.assertIn("first_progress_seconds", str(ctx_t.exception))
            with self.assertRaises(ValueError) as ctx_m:
                build_call(
                    provider="fireworks",
                    model="fictional-model",
                    first_progress_seconds=4.0,
                    hard_timeout_seconds=30.0,
                    max_tokens=0,
                )
            self.assertIn("max_tokens", str(ctx_m.exception))


class PriceInForceValidationTest(unittest.TestCase):
    """Issue #2533 defect 2: fail-closed finite non-negative price validation."""

    def test_price_in_force_rejects_non_finite_negative_and_invalid_values_in_every_column(self):
        for col_idx, col_name in enumerate(PRICE_COLUMNS):
            for label, bad in INVALID_PRICES:
                row = [Decimal("3.00"), Decimal("0.30"), Decimal("15.00")]
                row[col_idx] = bad
                conn = _FakeConn(lambda _sql, _params, r=tuple(row): r)
                with self.subTest(column=col_name, case=label):
                    with self.assertRaises(ValueError) as caught:
                        price_in_force(conn, "fireworks", "fictional-model")
                    self.assertNotIsInstance(caught.exception, UnpricedPair)
                    self.assertIn(col_name, str(caught.exception))

    def test_price_in_force_positive_controls_and_unpriced_pair(self):
        conn_std = _FakeConn(
            lambda _sql, _params: (Decimal("3.00"), Decimal("0.30"), Decimal("15.00"))
        )
        self.assertEqual(
            price_in_force(conn_std, "fireworks", "fictional-model"),
            (3.0, 0.3, 15.0),
        )

        conn_zero = _FakeConn(
            lambda _sql, _params: (Decimal("0"), Decimal("-0.0"), Decimal("0.00"))
        )
        prices = price_in_force(conn_zero, "fireworks", "fictional-model")
        self.assertEqual(prices, (0.0, 0.0, 0.0))
        self.assertTrue(all(math.copysign(1.0, p) == 1.0 for p in prices))

        conn_none = _FakeConn(lambda _sql, _params: None)
        with self.assertRaises(UnpricedPair):
            price_in_force(conn_none, "fireworks", "fictional-model")

    def test_worker_boot_pricing_gate_refuses_nan_and_infinity_fail_closed(self):
        window = lambda _now: "business_hours"  # noqa: E731
        for bad in (Decimal("NaN"), Decimal("Infinity")):
            def handler(sql, _params, bad_val=bad):
                if "spine.releases" in sql:
                    return ("issue-taxonomy/v0",)
                if "spine.ai_model_routing" in sql:
                    return ("fireworks", "fictional-model", "v1")
                if "spine.ai_model_prices" in sql:
                    return (bad_val, Decimal("0.30"), Decimal("15.00"))
                raise AssertionError(f"unexpected query: {sql}")

            conn = _FakeConn(handler)
            with mock.patch.dict(
                os.environ,
                {
                    PROVIDERS["fireworks"].key_env: "fw-test-fake-key-000000",
                    "SPINE_DATABASE_URL": "postgresql://fictional/unused",
                },
            ), mock.patch.object(worker, "durable_health", return_value=object()):
                with self.subTest(bad=bad, entry="understanding_gaps"):
                    with self.assertRaises(ValueError):
                        worker.understanding_gaps(conn, window_at=window)
                with self.subTest(bad=bad, entry="assemble_understanding"):
                    with self.assertRaises(ValueError):
                        worker.assemble_understanding(
                            conn, window_at=window, host="127.0.0.1", port=1
                        )


if __name__ == "__main__":
    unittest.main()
