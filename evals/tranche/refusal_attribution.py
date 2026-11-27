"""Read attribution for model refusals and client deadlines.

The runner seals a known client abort as `Abstained(cause=...)`. The
Anthropic adapter also returns a typed refusal for a native refusal stop
reason. These paths leave the machine failure kind and detail null. A typed
callback can supply an explanation in detail.

The recorder treats an observed machine failure kind or a wire-failure
detail as incompatible with these causes. Other explanatory notes are
compatible. These fields can establish consistency with the runner's
record, but cannot establish who produced those bytes.
"""
import builtins
import http.client
import re
import socket
import ssl
from collections.abc import Mapping

from packages.spine.understand.client import ProviderHTTPError

# The spellings the runner uses as `detail` when it seals a wire failure: a
# provider's reported kind, a truncated stream, an unmodelled abort, or
# `type(exc).__name__` of an exception from the connection. That is the type's
# own name, never a module's alias for it: `socket.error` seals "OSError" and
# `socket.timeout` seals "TimeoutError", so a note reading "error" or
# "timeout" is not one of these spellings.
_WIRE_DETAIL = re.compile(r"provider:.*|truncated after \d+ frame\(s\)|unmodelled:.*", re.DOTALL)
# Two more names the runner records for the shipped client's connection, each
# with the path that produces it. `client.stream_call` catches only OSError and
# HTTPException (client.py L643), and the runner seals any other exception as
# `transport_error` with its type's name (pipeline.py L349, L664-665):
# - "ValueError": `conn.request` (client.py L549) refuses a header value with
#   a line break, such as a provider key read with its trailing newline;
# - "UnicodeEncodeError": `conn.connect()` (client.py L532) cannot encode a
#   host with an empty label.
# Other classes the client defines are recorded in their own shapes first
# (pipeline.py L604, L641, L648), so their names are not reserved.
SHIPPED_CONNECTION_FAILURES = frozenset({"ValueError", "UnicodeEncodeError"})
# The adapter's JSON handlers let RecursionError propagate. The Anthropic
# assembler can also raise AttributeError or TypeError on decoded message,
# delta or usage objects. The runner seals these exact names as transport detail.
_SHIPPED_RESPONSE_FAILURES = frozenset({"AttributeError", "RecursionError", "TypeError"})
_WIRE_ERRORS = frozenset(
    value.__name__ for module in (builtins, socket, ssl, http.client) for value in vars(module).values()
    if isinstance(value, type) and issubclass(value, (OSError, http.client.HTTPException))
) | {ProviderHTTPError.__name__} | SHIPPED_CONNECTION_FAILURES | _SHIPPED_RESPONSE_FAILURES


def abort_attribution(recorded: Mapping) -> bool | None:
    """Read the evidence for a recorded refusal or client deadline.

    An observed contradiction takes precedence over a missing field.
    A complete, compatible pair establishes consistency.
    """
    detail = recorded.get("detail")
    if (recorded.get("failure_kind") is not None
            or isinstance(detail, str) and (detail in _WIRE_ERRORS or _WIRE_DETAIL.fullmatch(detail))):
        return False
    return None if {"failure_kind", "detail"} - recorded.keys() else True


def refusal_attribution(recorded: Mapping) -> bool | None:
    """Read the evidence for a recorded refusal."""
    if recorded.get("cause") != "refusal":
        raise ValueError("Not a recorded refusal")
    return abort_attribution(recorded)
