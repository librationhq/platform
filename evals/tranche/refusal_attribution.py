"""Read attribution for model refusals, client deadlines, and transport failures.

The runner seals a known client abort as `Abstained(cause=...)`, and the
Anthropic adapter returns a typed refusal for a native refusal stop reason.
Both shipped producers leave `failure_kind` and `detail` null.

Per the founder's ruling on #1030 (#829), an observed `failure_kind`
contradicts these causes (`False`), even when `detail` is missing. Any
missing field or non-null `detail` reads as not established (`None`),
removing the fragile exception-name deny-list. Only explicit
`failure_kind=None` and `detail=None` establish consistency (`True`).

By contrast, every shipped `transport_error` seal in `pipeline.py` records
a non-empty string `detail` (`unmodelled:...`, `provider:...`, truncation,
or the exception's class name). An omitted `detail` (compact or sealed
envelope) reads as not established (`None`), while an explicit null or
empty `detail` contradicts the pipeline (`False`).
"""
from collections.abc import Mapping
from unicodedata import category

from packages.spine.reasons import has_visible_character

_HANGUL_FILLERS = "\u115f\u1160\u3164\uffa0"


def has_readable_text(text: str) -> bool:
    """True when `text` contains at least one visible, non-filler base character."""
    return any(
        char != "\N{BRAILLE PATTERN BLANK}"
        and char not in _HANGUL_FILLERS
        and not category(char).startswith("M")
        and has_visible_character(char)
        for char in text
    )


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


def transport_attribution(recorded: Mapping) -> bool | None:
    """Read the evidence for a recorded transport failure.

    An omitted `detail` (such as a compact or sealed envelope) reads as not
    established (`None`); an explicit null, empty, whitespace-only, or
    invisible/filler-only `detail` contradicts the pipeline (`False`); a string
    `detail` with a readable base character establishes consistency (`True`).
    """
    if "detail" not in recorded:
        return None
    detail = recorded["detail"]
    return True if isinstance(detail, str) and has_readable_text(detail) else False


def refusal_attribution(recorded: Mapping) -> bool | None:
    """Read the evidence for a recorded refusal."""
    if recorded.get("cause") != "refusal":
        raise ValueError("Not a recorded refusal")
    return abort_attribution(recorded)
