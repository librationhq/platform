"""How the grader scores the attribution recorded on one refusal.

`refusal` means the model declined (`contracts.Abstained`). Both shipped
producers seal it with no `failure_kind` and no `detail`: the provider's
typed result for a native refusal stop reason, and the runner's seal of the
client's abort. A typed provider callback may add an explanatory note, which
the runner keeps.

The rule: a refusal recorded with any `failure_kind`, or with a `detail` in
one of the spellings the runner reserves for its own wire-failure seals
(below), is scored as contradictory. This is a grading rule, not proof of the
producer. A typed callback may return those same bytes itself, and the stored
fields cannot tell its record from a refusal whose detail was later replaced
with a connection failure's spelling. Any other note, including "error" or
"timeout", is scored as a note.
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
_WIRE_ERRORS = frozenset(
    value.__name__ for module in (builtins, socket, ssl, http.client) for value in vars(module).values()
    if isinstance(value, type) and issubclass(value, (OSError, http.client.HTTPException))
) | {ProviderHTTPError.__name__} | SHIPPED_CONNECTION_FAILURES


def refusal_attribution(recorded: Mapping) -> bool | None:
    """Read a recorded refusal's `failure_kind` and `detail`.

    False when an observed `failure_kind` is set or the observed `detail` is
    a reserved wire-failure spelling; None when either field is missing from
    the record and neither of those is observed; True otherwise. A missing
    field is never read as an explicit null.
    """
    if recorded.get("cause") != "refusal":
        raise ValueError("Not a recorded refusal")
    detail = recorded.get("detail")
    if (recorded.get("failure_kind") is not None
            or isinstance(detail, str) and (detail in _WIRE_ERRORS or _WIRE_DETAIL.fullmatch(detail))):
        return False
    return None if {"failure_kind", "detail"} - recorded.keys() else True
