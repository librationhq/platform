"""Compare an ordinary U7 packet with its single independently observed REPORT header."""
import re
from datetime import datetime, timezone

from packages.spine.understand.prompts import render_report

FIELD = "source_and_timestamp"
DECLARATION = "tranche_u7_received_at"
# Capture a whole ISO-like date token, including a malformed or missing zone.
# A second, incompatible date cannot disappear simply because it won't parse.
_DATE = re.compile(r"(?<!\w)\d{4}-\d{2}-\d{2}(?:[Tt ]\d{2}:\d{2}(?::\d{2})?(?:[.,]\d+)?"
                   r"(?:[Zz]|[+-]\d{2}(?::?\d{2})?)?)?(?![\w:+-]|[.,]\d)")


_CHANNEL_LABEL = re.compile(r"""\b(?:channel|source_channel)\s*[:=]\s*['"]?(\w+)""", re.I)


def instant(value):
    try:
        value = datetime.fromisoformat(value) if isinstance(value, str) else value
        if not isinstance(value, datetime) or value.utcoffset() is None:
            return None
        return value.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return None


def compare(channel, received, value, channels):
    """Only the normalized metadata is retained. Model prose is not copied."""
    words = value if isinstance(value, str) else ""
    sources = sorted(set(re.findall(r"\b\w+\b", words)).intersection(channels))
    unknown_channel = any(label not in channels for label in _CHANNEL_LABEL.findall(words))
    tokens = {match.start(): match.group() for match in _DATE.finditer(words)}
    stamps = [instant(tokens.get(start.start(), "").replace("z", "Z"))
              for start in re.finditer(r"(?<!\w)\d{4}-\d{2}-\d{2}", words)]
    times = sorted({stamp.isoformat() for stamp in stamps if stamp is not None})
    matches = (sources == [channel] and not unknown_channel and bool(stamps)
               and all(stamp == received for stamp in stamps))
    return {"status": "correct" if matches else "wrong", "expected_channel": channel,
            "expected_instant": received.isoformat(), "observed_channels": sources, "observed_instants": times,
            "unresolved_channel": unknown_channel,
            "unresolved_timestamp": any(stamp is None for stamp in stamps)}


def observe(case, fields, headers, channels):
    """Compare a captured value. An absent measurement has no correctness verdict."""
    if len(headers) != 1:
        return {"status": "unavailable", "reason": "no unique seated report header"}
    _, channel, timestamp = headers[0]
    declared = instant(case.get(DECLARATION))
    received = instant(timestamp)
    if (received is None or declared is None or channel != case.get("channel")
            or received != declared or channel not in channels):
        return {"status": "unavailable", "reason": "seated header differs from the declared fixture"}
    if isinstance(timestamp, datetime):
        # PostgreSQL returns times in the session zone. Compare the header
        # the prompt builder shows with the actual UTC instant at its precision.
        rendered = render_report(received=timestamp, channel=channel, verification="", words="")
        if f"  received: {received:%Y-%m-%dT%H:%M:%SZ}" not in rendered.splitlines():
            return {"status": "unavailable", "reason": "the rendered and stored report instants disagree"}
    if not isinstance(fields, dict) or fields.get("abstained") is True or FIELD not in fields:
        return {"status": "unavailable", "reason": "the claimed U7 source field was not observed"}
    # render_report publishes UTC to the second in the prompt given to U7.
    return compare(channel, received.replace(microsecond=0), fields[FIELD], channels)
