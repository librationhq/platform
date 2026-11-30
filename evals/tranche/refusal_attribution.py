"""Read attribution for model refusals and client deadlines.

The runner seals a known client abort as `Abstained(cause=...)`, and the
Anthropic adapter returns a typed refusal for a native refusal stop reason.
Both shipped producers leave `failure_kind` and `detail` null.

Per the founder's ruling on #1030 (#829), an observed `failure_kind`
contradicts these causes (`False`), even when `detail` is missing. Any
missing field or non-null `detail` reads as not established (`None`),
removing the fragile exception-name deny-list. Only explicit
`failure_kind=None` and `detail=None` establish consistency (`True`).
"""
from collections.abc import Mapping


def abort_attribution(recorded: Mapping) -> bool | None:
    """Read the evidence for a recorded refusal or client deadline.

    An observed machine failure kind contradicts these causes (`False`),
    taking precedence over a missing `detail`. Only explicit null
    `failure_kind` and null `detail` establish consistency (`True`); any
    missing field or non-null `detail` reads as not established (`None`).
    """
    if recorded.get("failure_kind") is not None:
        return False
    if {"failure_kind", "detail"} - recorded.keys():
        return None
    return True if recorded["detail"] is None else None


def refusal_attribution(recorded: Mapping) -> bool | None:
    """Read the evidence for a recorded refusal."""
    if recorded.get("cause") != "refusal":
        raise ValueError("Not a recorded refusal")
    return abort_attribution(recorded)
