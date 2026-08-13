"""**NO TEST IN THIS PACKAGE LEAVES THIS MACHINE.**

A door named the precondition ARC-ζ left standing: nothing STRUCTURALLY
prevented a future witness from making a real, billed model call. Omit
`build_call`'s `host=` override with a key in the environment and the call is
built against `api.anthropic.com` — every gate stays green while the founder's
card is charged and a fictional campus's prompts land in a provider's logs.

**WHY A RUNTIME TRIPWIRE AND NOT A SOURCE SCAN, MEASURED.** The obvious guard
— scan `tests/` for `build_call(`/`assemble_understanding(` and require a
loopback `host=` — is bypassable by construction: a variable host, a `**kw`
dict, a helper that builds the kwargs, or a witness calling
`make_anthropic_call`/`stream_call` DIRECTLY all pass it while reaching the
wire. `socket.socket.connect` is the chokepoint every in-process TCP client
must cross — `http.client` reaches it through `socket.create_connection`, and
TLS only wraps a socket that is already connected — so the guard sits there
and covers the paths nobody has written yet.

This module is imported before any test module in the package (that is what
`python3 -m unittest packages.spine.tests.test_x` does, and the shard runner
does the same), so the tripwire is armed before the first fixture runs.

**WHAT IS STILL ALLOWED, and it is everything the suite actually does:**
loopback in every form — the fixture's PostgreSQL on 127.0.0.1, the fake
providers that bind an ephemeral loopback port, the in-process TestClient — and
AF_UNIX paths, which are local by definition. `docker` is a SUBPROCESS and was
never in this process's reach either way.

**THE ONE RESIDUE, NAMED:** a refused connection may still have resolved a
hostname first (`create_connection` calls `getaddrinfo` before it connects), so
a DNS query can leave the machine even though no request, no prompt and no key
ever do. The thing that costs money and leaks content is the connection, and
the connection is what this refuses.
"""
import ipaddress
import socket

_LOOPBACK_NAMES = {"localhost", "localhost.", "ip6-localhost", ""}


def _is_loopback(address) -> bool:
    """Is this address on this machine? Anything not provably so is not."""
    if not isinstance(address, (tuple, list)) or not address:
        # An AF_UNIX path (a str/bytes), or a shape this guard does not
        # model. A unix socket cannot leave the host.
        return True
    host = address[0]
    if host in _LOOPBACK_NAMES:
        return True
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        # A NAME that is not `localhost` — `create_connection` resolves
        # before it connects, so seeing one here at all is unusual, and
        # unusual is not a reason to allow it.
        return False
    # `::ffff:127.0.0.1` is loopback and `is_loopback` says False for it —
    # refusing a legitimate mapped-loopback connect would be this guard
    # breaking the suite it protects.
    mapped = getattr(ip, "ipv4_mapped", None)
    return bool(ip.is_loopback or (mapped is not None and mapped.is_loopback))


def _arm(name: str) -> None:
    original = getattr(socket.socket, name)

    def refuse(self, address, *args, **kwargs):
        if not _is_loopback(address):
            raise RuntimeError(
                f"THE TEST SUITE MAY NOT LEAVE THIS MACHINE — {name} to "
                f"{address!r} was REFUSED. A witness reached a real host: if "
                "that is a model provider it is a BILLED call on the "
                "founder's key and fictional-campus prompts in someone "
                "else's logs, and it is non-deterministic besides. Point the "
                "witness at a local fake (`build_call`'s host override is "
                "loopback-only for exactly this reason).")
        return original(self, address, *args, **kwargs)

    setattr(socket.socket, name, refuse)


for _name in ("connect", "connect_ex"):
    _arm(_name)
