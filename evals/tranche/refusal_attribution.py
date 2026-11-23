"""What one recorded refusal establishes about its attribution.

`refusal` means the model declined (`contracts.Abstained`). Both shipped
producers seal it with no `failure_kind` and no `detail`: the provider's
typed result for a native refusal stop reason, and the runner's seal of the
client's abort. A typed provider callback may add an explanatory note, which
the runner keeps. Only the runner's wire failures write a kind or one of the
details below, so a refusal recorded with either is attributed to the wire.
"""
import builtins
import http.client
import re
import socket
import ssl
from collections.abc import Mapping

from packages.spine.understand.client import ProviderHTTPError

# What the runner seals as `detail` for a wire failure: a provider's reported
# kind, a truncated stream, an unmodelled abort, or `type(exc).__name__` of an
# exception from the connection. That is the type's own name, never a module's
# alias for it: `socket.error` seals "OSError" and `socket.timeout` seals
# "TimeoutError", so a note reading "error" or "timeout" stays a note.
_WIRE_DETAIL = re.compile(r"provider:.*|truncated after \d+ frame\(s\)|unmodelled:.*", re.DOTALL)
_WIRE_ERRORS = frozenset(
    value.__name__ for module in (builtins, socket, ssl, http.client) for value in vars(module).values()
    if isinstance(value, type) and issubclass(value, (OSError, http.client.HTTPException))
) | {ProviderHTTPError.__name__}


def refusal_attribution(recorded: Mapping) -> bool | None:
    """Read a recorded refusal's `failure_kind` and `detail`.

    False when an observed field attributes it to a wire failure; None when
    either field is missing from the record and nothing observed contradicts;
    True otherwise. A missing field is never read as an explicit null.
    """
    if recorded.get("cause") != "refusal":
        raise ValueError("Not a recorded refusal")
    detail = recorded.get("detail")
    if (recorded.get("failure_kind") is not None
            or isinstance(detail, str) and (detail in _WIRE_ERRORS or _WIRE_DETAIL.fullmatch(detail))):
        return False
    return None if {"failure_kind", "detail"} - recorded.keys() else True
