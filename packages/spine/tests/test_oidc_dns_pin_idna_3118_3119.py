"""Red-first regression witness for #3118 and #3119 in `packages/spine/api/oidc.py`.

Pure-stdlib test suite (runs on Python 3.12 and Python 3.14 with zero external
dependencies, zero DB, and zero outbound network calls) covering:

- `#3118` (P1 — OIDC SSRF & credential exfiltration via DNS resolution / rebinding):
  - Outbound `_OPENER` / `_fetch()` (`discover`, `exchange_code`, `fetch_jwks`)
    resolves `socket.getaddrinfo(ascii_host, port, type=socket.SOCK_STREAM)` ONCE
    per connection attempt, validates `_is_public_unicast_ip()` on EVERY returned
    A/AAAA record (fail-closed if ANY record is non-public or result is empty),
    and pins the TCP socket directly to a validated public IP without re-resolving
    DNS (closing TTL=0 DNS rebinding).
  - Iterates subsequent validated public IPs on connect failure without calling
    `socket.getaddrinfo()` again, closing every failed socket.
  - Preserves TLS SNI (`server_hostname=ascii_host`), canonical `Host` header
    (`ascii_host` or `ascii_host:port` for non-443 ports; bracketed for IPv6 —
    never the raw resolved IP), custom TLS context, timeout, `source_address`,
    and no-redirect response-closing semantics.
  - Hardens gated `http://` loopback transport (`SPINE_OIDC_ALLOW_HTTP_LOOPBACK`)
    to pin loopback IPs only, while preserving offline `_assert_reachable()` and
    browser-facing `authorization_url()` without DNS lookups.
- `#3119` (P2 — Discarded IDNA `ascii_host` & special-purpose IP ranges):
  - Rejects non-ASCII / non-canonical hostnames (`U+00AD` soft hyphen, `U+3002`
    ideographic full stop, `U+200B` ZWSP, raw Unicode IDNs, control/whitespace,
    trailing dots, zone IDs) in `_assert_public_host()`, `_assert_reachable()`,
    `authorization_url()`, `discover()`, `exchange_code()`, and `fetch_jwks()`
    while accepting canonical ASCII and punycode (`xn--...`) hostnames.
  - Blocks non-unicast / non-routable IANA special-purpose subnets in
    `_is_public_unicast_ip()` and `_assert_reachable()` (and DNS resolution):
    `192.88.99.0/24`, `192.0.0.9/32`, `192.0.0.10/32`, `192.0.0.0/24`,
    `2001:20::/28`, `2001:30::/28`, `::ffff:0:0/96`, `64:ff9b::/96`,
    `64:ff9b:1::/48`, `2002::/16`, `2001::/32`, and `100::/64`.

Fictional data only (`idp.example.edu`, `console.example.edu`, RFC-safe mock IPs).
"""
from __future__ import annotations

import io
import ipaddress
import json
import os
import socket
import ssl
import unittest
import urllib.error
import urllib.request
from unittest import mock

from packages.spine.api import oidc

_ISSUER = "https://idp.example.edu"
_CLIENT_ID = "libration-console-sandbox"
_CLIENT_SECRET = "fictional-3118-3119-client-secret"
_REDIRECT_URI = "https://console.example.edu/api/console/session/oidc/callback"
_STATE = "fictional-3118-state"
_NONCE = "fictional-3118-nonce"
_PUBLIC_IPV4_A = "93.184.216.34"
_PUBLIC_IPV4_B = "93.184.216.35"
_PUBLIC_IPV6 = "2606:2800:220:1:248:1893:25c8:1946"


def _addrinfo_v4(ip: str, port: int = 443) -> tuple:
    return (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", (ip, port))


def _addrinfo_v6(ip: str, port: int = 443, scope_id: int = 0) -> tuple:
    return (
        socket.AF_INET6,
        socket.SOCK_STREAM,
        socket.IPPROTO_TCP,
        "",
        (ip, port, 0, scope_id),
    )


def _http_json_response(
    payload: dict,
    *,
    status: int = 200,
    reason: str = "OK",
    extra_headers: dict[str, str] | None = None,
) -> bytes:
    body = json.dumps(payload).encode("utf-8")
    lines = [
        f"HTTP/1.1 {status} {reason}",
        "Content-Type: application/json",
        f"Content-Length: {len(body)}",
        "Connection: close",
    ]
    if extra_headers:
        for name, value in extra_headers.items():
            lines.append(f"{name}: {value}")
    head = ("\r\n".join(lines) + "\r\n\r\n").encode("ascii")
    return head + body


class _FakePinnedSocket:
    """In-memory TCP/TLS socket recording connect targets, timeout, bind, and wire bytes."""

    def __init__(
        self,
        family: int,
        socktype: int,
        proto: int,
        *,
        response_bytes: bytes = b"",
        connect_error: OSError | None = None,
    ) -> None:
        self.family = family
        self.socktype = socktype
        self.proto = proto
        self.timeout: float | None = None
        self.bound_address: tuple | None = None
        self.connected_address: tuple | None = None
        self.sockopts: list[tuple[int, int, int]] = []
        self.sent = bytearray()
        self.closed = False
        self._response_bytes = response_bytes
        self._connect_error = connect_error

    def settimeout(self, timeout: float | None) -> None:
        self.timeout = timeout

    def bind(self, address: tuple) -> None:
        self.bound_address = address

    def connect(self, address: tuple) -> None:
        self.connected_address = address
        if self._connect_error is not None:
            raise self._connect_error

    def setsockopt(self, level: int, optname: int, value: int) -> None:
        self.sockopts.append((level, optname, value))

    def sendall(self, data: bytes | bytearray | memoryview) -> None:
        self.sent.extend(data)

    def send(self, data: bytes | bytearray | memoryview) -> int:
        self.sent.extend(data)
        return len(data)

    def makefile(self, mode: str = "rb", buffering: int = -1):
        if "b" in mode:
            return io.BytesIO(self._response_bytes)
        return io.StringIO(self._response_bytes.decode("iso-8859-1"))

    def close(self) -> None:
        self.closed = True


class _FakeTlsContext:
    """Records `wrap_socket(..., server_hostname=...)` and returns the wrapped socket."""

    def __init__(self, *, wrap_error: BaseException | None = None) -> None:
        self.wrapped: list[tuple[_FakePinnedSocket, str | None]] = []
        self._wrap_error = wrap_error

    def wrap_socket(self, sock: _FakePinnedSocket, *, server_hostname: str | None = None):
        self.wrapped.append((sock, server_hostname))
        if self._wrap_error is not None:
            raise self._wrap_error
        return sock


def _extract_host_header(raw_http: bytes) -> str | None:
    head = raw_http.split(b"\r\n\r\n", 1)[0].decode("iso-8859-1")
    for line in head.split("\r\n")[1:]:
        name, _, value = line.partition(":")
        if name.lower() == "host":
            return value.strip()
    return None


def _build_pinned_https_opener(
    handler: urllib.request.HTTPSHandler,
) -> urllib.request.OpenerDirector:
    """Bare OpenerDirector mirroring `oidc._build_opener()` with no `ProxyHandler`."""
    opener = urllib.request.OpenerDirector()
    for h in (
        urllib.request.UnknownHandler(),
        handler,
        urllib.request.HTTPDefaultErrorHandler(),
        oidc._NoRedirect(),
        urllib.request.HTTPErrorProcessor(),
    ):
        opener.add_handler(h)
    return opener


class _EnvGuardTestCase(unittest.TestCase):
    def setUp(self) -> None:
        saved = os.environ.get("SPINE_OIDC_ALLOW_HTTP_LOOPBACK")

        def _restore() -> None:
            if saved is None:
                os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
            else:
                os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = saved

        self.addCleanup(_restore)
        os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
        self.prov = oidc.Provider(
            issuer=_ISSUER,
            client_id=_CLIENT_ID,
            client_secret=_CLIENT_SECRET,
        )


class OidcDnsPinningAndSsrfTest(_EnvGuardTestCase):
    """#3118: DNS resolution validation and IP-pinning on outbound OIDC connections."""

    def _get_https_handler(self) -> urllib.request.HTTPSHandler:
        for handler in oidc._OPENER.handlers:
            if isinstance(handler, urllib.request.HTTPSHandler):
                return handler
        self.fail("expected an HTTPSHandler installed on oidc._OPENER")

    def test_opener_installs_custom_dns_pinning_https_handler(self) -> None:
        handler = self._get_https_handler()
        self.assertIsNot(
            type(handler),
            urllib.request.HTTPSHandler,
            "oidc._OPENER must use a custom DNS-pinning HTTPSHandler, not stock HTTPSHandler",
        )

    def test_dns_resolution_to_private_imds_loopback_and_special_ips_blocks_all_outbound_calls(
        self,
    ) -> None:
        hostile_resolutions = (
            ("imds_v4", [_addrinfo_v4("169.254.169.254")]),
            ("loopback_v4", [_addrinfo_v4("127.0.0.1")]),
            ("rfc1918_10", [_addrinfo_v4("10.0.0.1")]),
            ("rfc1918_172", [_addrinfo_v4("172.16.0.1")]),
            ("rfc1918_192", [_addrinfo_v4("192.168.1.1")]),
            ("cgnat", [_addrinfo_v4("100.64.0.1")]),
            ("loopback_v6", [_addrinfo_v6("::1")]),
            ("ula_fc00", [_addrinfo_v6("fc00::1")]),
            ("ula_fd", [_addrinfo_v6("fd12:3456:789a::1")]),
            ("link_local_v6", [_addrinfo_v6("fe80::1")]),
            ("v4_mapped_imds", [_addrinfo_v6("::ffff:169.254.169.254")]),
            ("v4_mapped_loopback", [_addrinfo_v6("::ffff:127.0.0.1")]),
            ("deprecated_6to4_relay", [_addrinfo_v4("192.88.99.1")]),
            ("pcp_anycast", [_addrinfo_v4("192.0.0.9")]),
            ("turn_anycast", [_addrinfo_v4("192.0.0.10")]),
            ("orchidv2", [_addrinfo_v6("2001:20::1")]),
            ("drip", [_addrinfo_v6("2001:30::1")]),
            ("nat64_well_known", [_addrinfo_v6("64:ff9b::169.254.169.254")]),
            ("nat64_local", [_addrinfo_v6("64:ff9b:1::93.184.216.34")]),
            ("sixtofour", [_addrinfo_v6("2002:5db8:d822::1")]),
            ("teredo", [_addrinfo_v6("2001::1")]),
            ("discard_only", [_addrinfo_v6("100::1")]),
        )
        for allow_loopback in (None, "1"):
            if allow_loopback is None:
                os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
            else:
                os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = allow_loopback
            for label, addrinfos in hostile_resolutions:
                with self.subTest(allow_loopback=allow_loopback, case=label):
                    with (
                        mock.patch.object(
                            socket, "getaddrinfo", return_value=addrinfos
                        ) as gai_mock,
                        mock.patch.object(
                            socket,
                            "socket",
                            side_effect=AssertionError(
                                "socket must never be opened for non-public DNS target"
                            ),
                        ) as sock_mock,
                    ):
                        with self.assertRaises(ValueError) as d_ctx:
                            oidc.discover(_ISSUER)
                        self.assertNotIsInstance(d_ctx.exception, oidc.IssuerMismatch)
                        self.assertEqual(gai_mock.call_count, 1)

                        for auth_method in ("client_secret_basic", "client_secret_post"):
                            gai_mock.reset_mock()
                            with self.assertRaises(ValueError) as e_ctx:
                                oidc.exchange_code(
                                    {
                                        "token_endpoint": f"{_ISSUER}/token",
                                        "token_endpoint_auth_methods_supported": [auth_method],
                                    },
                                    self.prov,
                                    code="fictional-code",
                                    redirect_uri=_REDIRECT_URI,
                                )
                            self.assertNotIn(_CLIENT_SECRET, str(e_ctx.exception))
                            self.assertEqual(gai_mock.call_count, 1)

                        gai_mock.reset_mock()
                        with self.assertRaises(ValueError):
                            oidc.fetch_jwks({"jwks_uri": f"{_ISSUER}/jwks"})
                        self.assertEqual(gai_mock.call_count, 1)
                        sock_mock.assert_not_called()

    def test_mixed_public_and_private_dns_records_fail_closed_without_opening_any_socket(
        self,
    ) -> None:
        mixed_cases = (
            ("public_then_imds", [_addrinfo_v4(_PUBLIC_IPV4_A), _addrinfo_v4("169.254.169.254")]),
            ("public_v6_then_rfc1918", [_addrinfo_v6(_PUBLIC_IPV6), _addrinfo_v4("10.0.0.1")]),
            ("public_then_link_local_v6", [_addrinfo_v4(_PUBLIC_IPV4_A), _addrinfo_v6("fe80::1", scope_id=1)]),
            ("public_then_6to4_relay", [_addrinfo_v4(_PUBLIC_IPV4_A), _addrinfo_v4("192.88.99.1")]),
            ("empty_dns_answer", []),
            ("scoped_v6_zone_id", [_addrinfo_v6("fe80::1%eth0", scope_id=1)]),
            ("nonzero_v6_scope_id", [_addrinfo_v6(_PUBLIC_IPV6, scope_id=2)]),
        )
        for label, addrinfos in mixed_cases:
            with self.subTest(case=label):
                with (
                    mock.patch.object(
                        socket, "getaddrinfo", return_value=addrinfos
                    ) as gai_mock,
                    mock.patch.object(
                        socket,
                        "socket",
                        side_effect=AssertionError("socket must not open when any IP is non-public"),
                    ) as sock_mock,
                ):
                    with self.assertRaises(ValueError):
                        oidc._fetch(f"{_ISSUER}/jwks")
                    self.assertEqual(gai_mock.call_count, 1)
                    sock_mock.assert_not_called()

    def test_dns_rebinding_ttl0_is_defeated_by_single_resolution_and_ip_pinning(
        self,
    ) -> None:
        """If DNS flips to IMDS on a 2nd lookup, connection stays pinned to the 1st validated IP."""
        response_bytes = _http_json_response(
            {"id_token": "fictional.id.token", "token_type": "Bearer"}
        )
        created_sockets: list[_FakePinnedSocket] = []

        def fake_socket(family, socktype, proto=0):
            s = _FakePinnedSocket(
                family, socktype, proto, response_bytes=response_bytes
            )
            created_sockets.append(s)
            return s

        fake_ctx = _FakeTlsContext()
        handler = self._get_https_handler()

        # 1st lookup returns public IP; 2nd lookup simulates TTL=0 rebinding to IMDS.
        gai_side_effect = [
            [_addrinfo_v4(_PUBLIC_IPV4_A, 443)],
            [_addrinfo_v4("169.254.169.254", 443)],
        ]
        with (
            mock.patch.object(handler, "_context", fake_ctx),
            mock.patch.object(
                socket, "getaddrinfo", side_effect=gai_side_effect
            ) as gai_mock,
            mock.patch.object(socket, "socket", side_effect=fake_socket),
        ):
            token = oidc.exchange_code(
                {
                    "token_endpoint": f"{_ISSUER}/token",
                    "token_endpoint_auth_methods_supported": ["client_secret_basic"],
                },
                self.prov,
                code="fictional-code",
                redirect_uri=_REDIRECT_URI,
            )

        self.assertEqual(token, "fictional.id.token")
        # Exactly ONE getaddrinfo call — rebinding on a 2nd lookup cannot happen.
        self.assertEqual(gai_mock.call_count, 1)
        self.assertEqual(
            gai_mock.call_args,
            mock.call("idp.example.edu", 443, type=socket.SOCK_STREAM),
        )
        # TCP socket connected directly to the pinned public IP, NEVER hostname or IMDS.
        self.assertEqual(len(created_sockets), 1)
        sock = created_sockets[0]
        self.assertEqual(sock.connected_address, (_PUBLIC_IPV4_A, 443))
        self.assertEqual(sock.timeout, oidc.HTTP_TIMEOUT_SECONDS)
        # TLS SNI + cert hostname verification preserved as ascii_host, never raw IP.
        self.assertEqual(len(fake_ctx.wrapped), 1)
        self.assertEqual(fake_ctx.wrapped[0][1], "idp.example.edu")
        # HTTP Host header preserved as ascii_host, never raw IP.
        self.assertEqual(_extract_host_header(bytes(sock.sent)), "idp.example.edu")
        self.assertNotIn(_PUBLIC_IPV4_A.encode("ascii"), bytes(sock.sent))

    def test_connect_failover_iterates_validated_ips_without_re_resolving_dns(
        self,
    ) -> None:
        response_bytes = _http_json_response({"keys": []})
        created_sockets: list[_FakePinnedSocket] = []

        def fake_socket(family, socktype, proto=0):
            err = ConnectionRefusedError("first public IP unreachable") if not created_sockets else None
            s = _FakePinnedSocket(
                family,
                socktype,
                proto,
                response_bytes=response_bytes,
                connect_error=err,
            )
            created_sockets.append(s)
            return s

        fake_ctx = _FakeTlsContext()
        handler = self._get_https_handler()

        def single_gai(host, port, **kwargs):
            if single_gai.calls > 0:
                raise AssertionError("must not re-resolve DNS during IP failover")
            single_gai.calls += 1
            return [
                _addrinfo_v4(_PUBLIC_IPV4_A, port),
                _addrinfo_v4(_PUBLIC_IPV4_B, port),
            ]

        single_gai.calls = 0

        with (
            mock.patch.object(handler, "_context", fake_ctx),
            mock.patch.object(socket, "getaddrinfo", side_effect=single_gai),
            mock.patch.object(socket, "socket", side_effect=fake_socket),
        ):
            keys = oidc.fetch_jwks({"jwks_uri": f"{_ISSUER}/jwks"})

        self.assertEqual(keys, [])
        self.assertEqual(single_gai.calls, 1)
        self.assertEqual(len(created_sockets), 2)
        self.assertEqual(created_sockets[0].connected_address, (_PUBLIC_IPV4_A, 443))
        self.assertTrue(created_sockets[0].closed)
        self.assertEqual(created_sockets[1].connected_address, (_PUBLIC_IPV4_B, 443))
        self.assertEqual(fake_ctx.wrapped[0][1], "idp.example.edu")
        self.assertEqual(
            _extract_host_header(bytes(created_sockets[1].sent)),
            "idp.example.edu",
        )

    def test_non_443_port_uppercase_host_and_ipv6_preserve_canonical_host_and_sni(
        self,
    ) -> None:
        cases = (
            (
                "non_443_port",
                "https://idp.example.edu:8443/jwks",
                "idp.example.edu",
                8443,
                [_addrinfo_v4(_PUBLIC_IPV4_A, 8443)],
                (_PUBLIC_IPV4_A, 8443),
                "idp.example.edu",
                "idp.example.edu:8443",
            ),
            (
                "explicit_443_uppercase_host",
                "https://IDP.EXAMPLE.EDU:443/jwks",
                "idp.example.edu",
                443,
                [_addrinfo_v4(_PUBLIC_IPV4_A, 443)],
                (_PUBLIC_IPV4_A, 443),
                "idp.example.edu",
                "idp.example.edu",
            ),
            (
                "punycode_ascii_host",
                "https://xn--caf-dma.example.edu/jwks",
                "xn--caf-dma.example.edu",
                443,
                [_addrinfo_v4(_PUBLIC_IPV4_A, 443)],
                (_PUBLIC_IPV4_A, 443),
                "xn--caf-dma.example.edu",
                "xn--caf-dma.example.edu",
            ),
            (
                "ipv6_literal_non_443",
                f"https://[{_PUBLIC_IPV6}]:8443/jwks",
                _PUBLIC_IPV6,
                8443,
                [_addrinfo_v6(_PUBLIC_IPV6, 8443)],
                (_PUBLIC_IPV6, 8443, 0, 0),
                _PUBLIC_IPV6,
                f"[{_PUBLIC_IPV6}]:8443",
            ),
        )
        handler = self._get_https_handler()
        for (
            label,
            url,
            expected_gai_host,
            expected_port,
            addrinfos,
            expected_sockaddr,
            expected_sni,
            expected_host_hdr,
        ) in cases:
            with self.subTest(case=label):
                response_bytes = _http_json_response({"keys": []})
                created_sockets: list[_FakePinnedSocket] = []

                def fake_socket(family, socktype, proto=0):
                    s = _FakePinnedSocket(
                        family, socktype, proto, response_bytes=response_bytes
                    )
                    created_sockets.append(s)
                    return s

                fake_ctx = _FakeTlsContext()
                with (
                    mock.patch.object(handler, "_context", fake_ctx),
                    mock.patch.object(
                        socket, "getaddrinfo", return_value=addrinfos
                    ) as gai_mock,
                    mock.patch.object(socket, "socket", side_effect=fake_socket),
                ):
                    keys = oidc.fetch_jwks({"jwks_uri": url})

                self.assertEqual(keys, [])
                self.assertEqual(
                    gai_mock.call_args,
                    mock.call(expected_gai_host, expected_port, type=socket.SOCK_STREAM),
                )
                self.assertEqual(created_sockets[0].connected_address, expected_sockaddr)
                self.assertEqual(fake_ctx.wrapped[0][1], expected_sni)
                self.assertEqual(
                    _extract_host_header(bytes(created_sockets[0].sent)),
                    expected_host_hdr,
                )

    def test_custom_tls_context_source_address_and_no_redirect_rules_preserved(
        self,
    ) -> None:
        handler_cls = type(self._get_https_handler())
        fake_ctx = _FakeTlsContext()
        response_bytes = _http_json_response(
            {"error": "moved"},
            status=302,
            reason="Found",
            extra_headers={"Location": "https://169.254.169.254/latest/meta-data/"},
        )
        created_sockets: list[_FakePinnedSocket] = []

        def fake_socket(family, socktype, proto=0):
            s = _FakePinnedSocket(
                family, socktype, proto, response_bytes=response_bytes
            )
            created_sockets.append(s)
            return s

        # Custom context + source_address on a dedicated handler instance.
        custom_handler = handler_cls(
            context=fake_ctx, source_address=("0.0.0.0", 0)
        )
        custom_opener = _build_pinned_https_opener(custom_handler)
        req = urllib.request.Request(f"{_ISSUER}/jwks")

        # First verify custom context and source_address propagate on 200 OK.
        ok_bytes = _http_json_response({"keys": []})
        with (
            mock.patch.object(
                socket, "getaddrinfo", return_value=[_addrinfo_v4(_PUBLIC_IPV4_A, 443)]
            ),
            mock.patch.object(
                socket,
                "socket",
                side_effect=lambda f, t, p=0: created_sockets.append(
                    _FakePinnedSocket(f, t, p, response_bytes=ok_bytes)
                )
                or created_sockets[-1],
            ),
        ):
            with custom_opener.open(req, timeout=2.5) as resp:
                self.assertEqual(json.loads(resp.read()), {"keys": []})
        self.assertEqual(created_sockets[0].bound_address, ("0.0.0.0", 0))
        self.assertEqual(created_sockets[0].timeout, 2.5)
        self.assertEqual(fake_ctx.wrapped[0][1], "idp.example.edu")

        # Verify oidc._OPENER still refuses 302 redirects without following Location.
        handler = self._get_https_handler()
        redirect_ctx = _FakeTlsContext()
        created_sockets.clear()
        with (
            mock.patch.object(handler, "_context", redirect_ctx),
            mock.patch.object(
                socket, "getaddrinfo", return_value=[_addrinfo_v4(_PUBLIC_IPV4_A, 443)]
            ) as gai_mock,
            mock.patch.object(socket, "socket", side_effect=fake_socket),
        ):
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                oidc._fetch(f"{_ISSUER}/jwks")
        self.assertEqual(ctx.exception.code, 302)
        self.assertEqual(gai_mock.call_count, 1)

    def test_custom_pinned_opener_ignores_ambient_proxy_and_refuses_explicit_proxy(
        self,
    ) -> None:
        proxy_url = "http://127.0.0.1:9999"
        handler_cls = type(self._get_https_handler())
        fake_ctx = _FakeTlsContext()
        ok_bytes = _http_json_response({"keys": []})
        created_sockets: list[_FakePinnedSocket] = []

        def fake_socket(family, socktype, proto=0):
            s = _FakePinnedSocket(family, socktype, proto, response_bytes=ok_bytes)
            created_sockets.append(s)
            return s

        proxy_env = {
            "HTTPS_PROXY": proxy_url,
            "HTTP_PROXY": proxy_url,
            "ALL_PROXY": proxy_url,
            "https_proxy": proxy_url,
            "http_proxy": proxy_url,
            "all_proxy": proxy_url,
        }
        with (
            mock.patch.dict(os.environ, proxy_env),
            mock.patch.object(
                urllib.request,
                "getproxies",
                return_value={"http": proxy_url, "https": proxy_url},
            ) as getproxies_mock,
        ):
            custom_handler = handler_cls(
                context=fake_ctx, source_address=("0.0.0.0", 0)
            )
            custom_opener = _build_pinned_https_opener(custom_handler)
            fresh_prod_opener = oidc._build_opener()
            for label, opener in (
                ("custom_opener", custom_opener),
                ("prod_global_opener", oidc._OPENER),
                ("prod_fresh_opener", fresh_prod_opener),
            ):
                with self.subTest(no_proxy_handler=label):
                    self.assertFalse(
                        any(
                            isinstance(h, urllib.request.ProxyHandler)
                            for h in opener.handlers
                        )
                    )
            getproxies_mock.assert_not_called()

            req = urllib.request.Request(f"{_ISSUER}/jwks")
            with (
                mock.patch.object(
                    socket,
                    "getaddrinfo",
                    return_value=[_addrinfo_v4(_PUBLIC_IPV4_A, 443)],
                ) as gai_mock,
                mock.patch.object(socket, "socket", side_effect=fake_socket),
            ):
                with custom_opener.open(req, timeout=2.5) as resp:
                    self.assertEqual(json.loads(resp.read()), {"keys": []})

            self.assertEqual(gai_mock.call_count, 1)
            self.assertEqual(len(created_sockets), 1)
            self.assertEqual(
                created_sockets[0].connected_address, (_PUBLIC_IPV4_A, 443)
            )
            self.assertEqual(created_sockets[0].bound_address, ("0.0.0.0", 0))
            self.assertEqual(created_sockets[0].timeout, 2.5)
            self.assertEqual(fake_ctx.wrapped[0][1], "idp.example.edu")
            self.assertEqual(
                _extract_host_header(bytes(created_sockets[0].sent)),
                "idp.example.edu",
            )
            getproxies_mock.assert_not_called()

            # Production proxy refusal in `_PinnedHTTPSHandler` / `_PinnedHTTPSConnection`
            # stays intact on both custom bare opener and production `oidc._OPENER`.
            for opener_label, opener in (
                ("custom_opener", custom_opener),
                ("prod_opener", oidc._OPENER),
            ):
                for proxy_type in ("https", "http"):
                    with self.subTest(opener=opener_label, proxy_type=proxy_type):
                        proxied_req = urllib.request.Request(f"{_ISSUER}/jwks")
                        proxied_req.set_proxy("127.0.0.1:9999", proxy_type)
                        with (
                            mock.patch.object(
                                socket,
                                "getaddrinfo",
                                side_effect=AssertionError(
                                    "must not resolve DNS for proxied request"
                                ),
                            ),
                            mock.patch.object(
                                socket,
                                "socket",
                                side_effect=AssertionError(
                                    "must not open socket for proxied request"
                                ),
                            ),
                        ):
                            with self.assertRaisesRegex(
                                ValueError, "HTTP proxy tunneling is not supported"
                            ):
                                opener.open(proxied_req, timeout=2.5)

    def test_tls_handshake_failure_closes_underlying_pinned_socket(self) -> None:
        created_sockets: list[_FakePinnedSocket] = []

        def fake_socket(family, socktype, proto=0):
            s = _FakePinnedSocket(family, socktype, proto)
            created_sockets.append(s)
            return s

        failing_ctx = _FakeTlsContext(wrap_error=ssl.SSLCertVerificationError("hostname mismatch"))
        handler = self._get_https_handler()
        with (
            mock.patch.object(handler, "_context", failing_ctx),
            mock.patch.object(
                socket, "getaddrinfo", return_value=[_addrinfo_v4(_PUBLIC_IPV4_A, 443)]
            ),
            mock.patch.object(socket, "socket", side_effect=fake_socket),
        ):
            with self.assertRaises(urllib.error.URLError):
                oidc._fetch(f"{_ISSUER}/jwks")
        self.assertEqual(len(created_sockets), 1)
        self.assertTrue(created_sockets[0].closed)

    def test_gated_http_loopback_pins_loopback_only_without_real_sockets(
        self,
    ) -> None:
        # Without the loopback flag, direct _OPENER.open on http:// must refuse.
        with mock.patch.object(
            socket,
            "socket",
            side_effect=AssertionError("socket must not open without loopback flag"),
        ):
            with self.assertRaises(ValueError):
                oidc._OPENER.open(
                    urllib.request.Request("http://127.0.0.1:8080/jwks"),
                    timeout=1.0,
                )

        # With the flag, poisoned localhost -> IMDS or mixed loopback+private must refuse.
        os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = "1"
        for label, addrinfos in (
            ("localhost_to_imds", [_addrinfo_v4("169.254.169.254", 8080)]),
            (
                "localhost_mixed_loopback_and_private",
                [_addrinfo_v4("127.0.0.1", 8080), _addrinfo_v4("10.0.0.1", 8080)],
            ),
            ("localhost_to_v4_mapped_loopback", [_addrinfo_v6("::ffff:127.0.0.1", 8080)]),
        ):
            with self.subTest(case=label):
                with (
                    mock.patch.object(socket, "getaddrinfo", return_value=addrinfos),
                    mock.patch.object(
                        socket,
                        "socket",
                        side_effect=AssertionError(
                            "socket must not open to non-loopback HTTP target"
                        ),
                    ),
                ):
                    with self.assertRaises(ValueError):
                        oidc._fetch("http://localhost:8080/jwks")

        # Positive control: native loopback resolution pins 127.0.0.1 and preserves Host.
        response_bytes = _http_json_response({"keys": []})
        created_sockets: list[_FakePinnedSocket] = []

        def fake_socket(family, socktype, proto=0):
            s = _FakePinnedSocket(
                family, socktype, proto, response_bytes=response_bytes
            )
            created_sockets.append(s)
            return s

        with (
            mock.patch.object(
                socket, "getaddrinfo", return_value=[_addrinfo_v4("127.0.0.1", 8080)]
            ) as gai_mock,
            mock.patch.object(socket, "socket", side_effect=fake_socket),
        ):
            keys = oidc.fetch_jwks({"jwks_uri": "http://localhost:8080/jwks"})
        self.assertEqual(keys, [])
        self.assertEqual(gai_mock.call_count, 1)
        self.assertEqual(created_sockets[0].connected_address, ("127.0.0.1", 8080))
        self.assertEqual(
            _extract_host_header(bytes(created_sockets[0].sent)),
            "localhost:8080",
        )

    def test_offline_assert_reachable_and_authorization_url_do_not_require_dns(
        self,
    ) -> None:
        with mock.patch.object(
            socket,
            "getaddrinfo",
            side_effect=AssertionError("offline validation must not call getaddrinfo"),
        ):
            for url in (
                "https://idp.example.edu/authorize",
                "https://xn--caf-dma.example.edu/authorize",
                f"https://{_PUBLIC_IPV4_A}/authorize",
                f"https://[{_PUBLIC_IPV6}]/authorize",
            ):
                with self.subTest(url=url):
                    oidc._assert_reachable(url)
                    auth_url = oidc.authorization_url(
                        {"authorization_endpoint": url},
                        self.prov,
                        redirect_uri=_REDIRECT_URI,
                        state=_STATE,
                        nonce=_NONCE,
                    )
                    self.assertTrue(auth_url.startswith(f"{url}?"))


class OidcCanonicalIdnaAndSpecialIpRangesTest(_EnvGuardTestCase):
    """#3119: Canonical ASCII/punycode hostnames and IANA special-purpose IP blocks."""

    def test_non_ascii_and_non_canonical_hostnames_rejected_everywhere(self) -> None:
        bad_hosts = (
            ("soft_hyphen_middle", "idp\u00ad.example.edu"),
            ("soft_hyphen_end", "idp.example.edu\u00ad"),
            ("ideographic_full_stop", "idp\u3002example\u3002edu"),
            ("mixed_ideographic_stop", "idp.example\u3002edu"),
            ("fullwidth_full_stop", "idp\uff0eexample.edu"),
            ("halfwidth_ideographic_stop", "idp\uff61example.edu"),
            ("zwsp_middle", "idp\u200b.example.edu"),
            ("zwsp_leading", "\u200bidp.example.edu"),
            ("zwnj", "idp\u200c.example.edu"),
            ("zwj", "idp\u200d.example.edu"),
            ("bom", "idp\ufeff.example.edu"),
            ("raw_unicode_latin", "caf\u00e9.example.edu"),
            ("raw_unicode_greek", "\u03b2\u03cc\u03bb\u03bf\u03c3.example.edu"),
            ("trailing_dot", "idp.example.edu."),
            ("leading_dot", ".idp.example.edu"),
            ("empty_label", "idp..example.edu"),
            ("control_cr", "idp.example.edu\r"),
            ("control_lf", "idp.example.edu\n"),
            ("whitespace", "idp.example.edu "),
            ("ipv6_zone_id", f"{_PUBLIC_IPV6}%eth0"),
        )
        with mock.patch.object(
            oidc._OPENER,
            "open",
            side_effect=AssertionError("transport must not run on non-canonical host"),
        ):
            for label, bad_host in bad_hosts:
                with self.subTest(case=label, host=repr(bad_host)):
                    with self.assertRaises(ValueError):
                        oidc._assert_public_host(bad_host)

                    bad_url = f"https://{bad_host}/authorize"
                    with self.assertRaises(ValueError):
                        oidc._assert_reachable(bad_url)

                    with self.assertRaises(ValueError):
                        oidc.authorization_url(
                            {"authorization_endpoint": bad_url},
                            self.prov,
                            redirect_uri=_REDIRECT_URI,
                            state=_STATE,
                            nonce=_NONCE,
                        )

                    with self.assertRaises(ValueError) as d_ctx:
                        oidc.discover(f"https://{bad_host}")
                    self.assertNotIsInstance(d_ctx.exception, oidc.IssuerMismatch)

                    with self.assertRaises(ValueError):
                        oidc.exchange_code(
                            {"token_endpoint": f"https://{bad_host}/token"},
                            self.prov,
                            code="fictional-code",
                            redirect_uri=_REDIRECT_URI,
                        )

                    with self.assertRaises(ValueError):
                        oidc.fetch_jwks({"jwks_uri": f"https://{bad_host}/jwks"})

    def test_canonical_ascii_and_punycode_hostnames_are_accepted(self) -> None:
        good_hosts = (
            "idp.example.edu",
            "IDP.EXAMPLE.EDU",
            "xn--caf-dma.example.edu",
            "XN--CAF-DMA.EXAMPLE.EDU",
            "xn--nxasmq6b.example.edu",
            _PUBLIC_IPV4_A,
            _PUBLIC_IPV6,
        )
        for host in good_hosts:
            with self.subTest(host=host):
                oidc._assert_public_host(host)
                url_host = f"[{host}]" if ":" in host else host
                oidc._assert_reachable(f"https://{url_host}/authorize")

    def test_special_purpose_non_unicast_and_non_routable_ip_ranges_are_blocked(
        self,
    ) -> None:
        blocked_ips = (
            # RFC 7526 deprecated 6to4 relay anycast (192.88.99.0/24)
            "192.88.99.0",
            "192.88.99.1",
            "192.88.99.255",
            # RFC 7723 PCP anycast & RFC 8155 TURN anycast & RFC 6890 192.0.0.0/24
            "192.0.0.9",
            "192.0.0.10",
            "192.0.0.1",
            # RFC 7343 ORCHIDv2 (2001:20::/28)
            "2001:20::",
            "2001:20::1",
            "2001:2f:ffff:ffff:ffff:ffff:ffff:ffff",
            # RFC 9374 DRIP (2001:30::/28)
            "2001:30::",
            "2001:30::1",
            "2001:3f:ffff:ffff:ffff:ffff:ffff:ffff",
            # Other IETF Protocol Assignments (2001::/23)
            "2001:1::1",
            "2001:1::2",
            "2001:3::1",
            "2001:4:112::1",
            # IPv4-mapped IPv6 (::ffff:0:0/96)
            "::ffff:192.88.99.1",
            "::ffff:192.0.0.9",
            "::ffff:192.0.0.10",
            "::ffff:169.254.169.254",
            f"::ffff:{_PUBLIC_IPV4_A}",
            # NAT64 (64:ff9b::/96 and 64:ff9b:1::/48)
            f"64:ff9b::{_PUBLIC_IPV4_A}",
            "64:ff9b::169.254.169.254",
            f"64:ff9b:1::{_PUBLIC_IPV4_A}",
            "64:ff9b:1::127.0.0.1",
            # 6to4 (2002::/16), Teredo (2001::/32), Discard-Only (100::/64)
            "2002:5db8:d822::1",
            "2002:7f00:0001::1",
            "2001:0000:5db8:d822:0000:0000:a247:27dd",
            "2001::1",
            "100::",
            "100::1",
        )
        for ip_str in blocked_ips:
            with self.subTest(ip=ip_str):
                addr = ipaddress.ip_address(ip_str)
                self.assertFalse(
                    oidc._is_public_unicast_ip(addr),
                    f"{ip_str} must NOT be classified as a public unicast IP",
                )
                url_host = f"[{ip_str}]" if isinstance(addr, ipaddress.IPv6Address) else ip_str
                with self.assertRaises(ValueError):
                    oidc._assert_reachable(f"https://{url_host}/authorize")

        # Positive controls: globally routable public unicast IPs remain accepted.
        for public_ip in (_PUBLIC_IPV4_A, _PUBLIC_IPV4_B, _PUBLIC_IPV6):
            with self.subTest(public_ip=public_ip):
                self.assertTrue(oidc._is_public_unicast_ip(ipaddress.ip_address(public_ip)))


if __name__ == "__main__":
    unittest.main()
