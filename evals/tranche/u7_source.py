"""Compare an ordinary U7 packet with its single independently observed REPORT header."""
import re
from datetime import datetime, timezone

from packages.spine.understand.prompts import render_report

FIELD = "source_and_timestamp"
DECLARATION = "tranche_u7_received_at"
TIMESTAMP_VERSION = 2
# An extended date is recognizable on its own. A basic date needs a clock
# marker to distinguish it from an ordinary eight-digit report identifier.
# Keeping the date when its clock is malformed makes a competing stamp visible.
_STAMP = re.compile(
    r"(?<!\w)(?:\d{4}-\d{2}-\d{2}|\d{8}(?=[Tt]| \d{2}))"
    r"(?:[Tt ]\d{2}(?::?\d{2}){0,2}(?:[.,]\d+)?"
    r"(?:[Zz]|[+-](?:[01]\d|2[0-3])(?::?[0-5]\d)?)?(?![\w:+-]|[.,]\d))?"
)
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


def compare(channel, received, value, channels):
    """Only the normalized metadata is retained. Model prose is not copied."""
    words = value if isinstance(value, str) else ""
    sources = sorted(set(re.findall(r"\b\w+\b", words)).intersection(channels))
    unknown_channel = any(label not in channels for label in _CHANNEL_LABEL.findall(words))
    stamps = [instant(match.group().replace("z", "Z")) for match in _STAMP.finditer(words)]
    times = sorted({stamp.isoformat() for stamp in stamps if stamp is not None})
    matches = (sources == [channel] and not unknown_channel and bool(stamps)
               and all(stamp == received for stamp in stamps))
    return {"status": "correct" if matches else "wrong", "timestamp_version": TIMESTAMP_VERSION,
            "expected_channel": channel,
            "expected_instant": received.isoformat(), "observed_channels": sources, "observed_instants": times,
            "unresolved_channel": unknown_channel,
            "unresolved_timestamp": any(stamp is None for stamp in stamps)}


def retained_grade(case, observation, channels):
    """Can the normalized evidence still support its recorded source grade?"""
    channel = case["channel"]
    received = instant(case[DECLARATION])
    if received is None or instant(observation.get("expected_instant")) != received.replace(microsecond=0):
        return False
    sources, values = observation.get("observed_channels"), observation.get("observed_instants")
    if (observation.get("expected_channel") != channel or not isinstance(sources, list)
            or not all(isinstance(source, str) and source in channels for source in sources)
            or not isinstance(values, list) or not all(isinstance(value, str) for value in values)
            or type(observation.get("unresolved_channel")) is not bool
            or type(observation.get("unresolved_timestamp")) is not bool):
        return False
    stamps = [instant(value) for value in values]
    if None in stamps:
        return False
    contradiction = (sources != [channel] or observation["unresolved_channel"]
                     or any(stamp != received.replace(microsecond=0) for stamp in stamps))
    if observation.get("timestamp_version") == TIMESTAMP_VERSION:
        wrong = contradiction or not stamps or observation["unresolved_timestamp"]
        return observation.get("status") == ("wrong" if wrong else "correct")
    # The old extractor could omit a basic timestamp, including a conflicting
    # one. An independently wrong channel or retained instant still holds.
    return observation.get("timestamp_version") is None and observation.get("status") == "wrong" and contradiction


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
