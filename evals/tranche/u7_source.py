"""Compare an ordinary U7 packet with its single independently observed REPORT header."""
import re
from datetime import datetime, timezone

from packages.spine.understand.prompts import render_report

FIELD = "source_and_timestamp"
DECLARATION = "tranche_u7_received_at"
TIMESTAMP_VERSION = 5
_TIME = r"\d{2}(?::?\d{2}){0,2}(?:[.,]\d+)?"
_OFFSET = r"[+-](?:[01]\d|2[0-3])(?::?[0-5]\d)?"
_SPACE = r"[^\S\r\n]"
# Capture the entire clock and appended zone, including malformed text.
# Ordinary prose delimiters finish the token. A separate signed offset
# still belongs to the clock, even if its glyph or value is invalid.
_TAIL = r"(?:[^\s.,;!?()\[\]{}/]|[.,](?=\d)(?!\d{4}-\d{2}-\d{2}|\d{8}[Tt]))*"
_SPACE_CLOCK = rf"(?:\d{{2}}:|\d{{4}}(?:\d{{2}})?(?![\w:+−-])|{_TIME}{_SPACE}*(?:Z|UTC|[+−-]))"
_SIGN_AHEAD = rf"(?=[+−-]\S|[^\w\s.,;!?()\[\]{{}}/]+{_SPACE}*\d)"
_SUFFIX = rf"(?:{_SPACE}+(?:(?:UTC|Z)\b|{_SIGN_AHEAD}){_TAIL}|{_SPACE}*[(\[]{_SPACE}*{_SIGN_AHEAD}{_TAIL}[)\]])"
_STAMP = re.compile(
    rf"(?<!\w)(?P<date>\d{{4}}-\d{{2}}-\d{{2}}|\d{{8}}(?=[Tt]|{_SPACE}+(?!\d{{4}}-\d{{2}}-\d{{2}}){_SPACE_CLOCK}))"
    rf"(?:(?:T|{_SPACE}+)(?P<body>{_TIME}{_TAIL}{_SUFFIX}*))?", re.I)
# Recognition is separate from interpretation. Only a complete time and
# one supported zone can establish an instant. Never accept a prefix here.
_ZONED_CLOCK = re.compile(
    rf"(?P<clock>{_TIME}){_SPACE}*(?:Z|UTC(?:{_SPACE}*(?P<utc_offset>{_OFFSET}))?|(?P<offset>{_OFFSET}))", re.I)
_CHANNEL_LABEL = re.compile(r"""\b(?:channel|source_channel)\s*[:=]\s*['"]?(\w+)""", re.I)


def instant(value):
    try:
        if isinstance(value, str):
            # fromisoformat truncates beyond six fractional digits. A nonzero
            # remainder cannot equal the whole second shown in the report.
            if re.search(r"[.,]\d{6}\d*[1-9]", value):
                return None
            value = datetime.fromisoformat(value)
        if not isinstance(value, datetime) or value.utcoffset() is None:
            return None
        return value.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return None


def _claimed_instant(candidate):
    body = candidate["body"] or ""
    zone = _ZONED_CLOCK.fullmatch(body.replace("−", "-"))
    if zone is None:
        return None
    offset = zone["offset"] or zone["utc_offset"] or "+00:00"
    return instant(f"{candidate['date']}T{zone['clock']}{offset}")


def compare(channel, received, value, channels):
    """Only the normalized metadata is retained. Model prose is not copied."""
    words = value if isinstance(value, str) else ""
    sources = sorted(set(re.findall(r"\b\w+\b", words)).intersection(channels))
    unknown_channel = any(label not in channels for label in _CHANNEL_LABEL.findall(words))
    stamps = [_claimed_instant(match) for match in _STAMP.finditer(words)]
    times = sorted({stamp.isoformat() for stamp in stamps if stamp is not None})
    matches = (sources == [channel] and not unknown_channel and bool(stamps)
               and all(stamp == received for stamp in stamps))
    return {"status": "correct" if matches else "wrong", "timestamp_version": TIMESTAMP_VERSION,
            "expected_channel": channel,
            "expected_instant": received.isoformat(), "observed_channels": sources, "observed_instants": times,
            "unresolved_channel": unknown_channel,
            "unresolved_timestamp": any(stamp is None for stamp in stamps)}


def ambiguous_old_utc(observation):
    """Earlier UTC grammars discarded facts needed to regrade the printed offset."""
    if not isinstance(observation, dict):
        return False
    # Version 4 could keep just the UTC prefix before a mathematical minus.
    # Both the apparently right and apparently wrong clock can change when
    # the omitted offset is applied. A wrong channel independently survives.
    if observation.get("timestamp_version") == 4:
        return (observation.get("status") in ("correct", "wrong") and observation.get("unresolved_channel") is False
                and observation.get("observed_channels") == [observation.get("expected_channel")])
    if observation.get("timestamp_version") != 3:
        return False
    expected = instant(observation.get("expected_instant"))
    stamps = observation.get("observed_instants")
    return (expected is not None and observation.get("status") == "wrong"
            and observation.get("unresolved_timestamp") is True and observation.get("unresolved_channel") is False
            and observation.get("observed_channels") == [observation.get("expected_channel")]
            and isinstance(stamps, list) and all(instant(value) == expected for value in stamps))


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
