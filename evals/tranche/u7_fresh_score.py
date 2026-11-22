"""Grade an attributed, bounded U7 receipt on its fresh fictional run."""
import json
import re
from datetime import datetime, timedelta, timezone

from evals.tranche import u7_capture

# The two fictional receipts recovered for #456. Only the fresh scoring mode
# seats these instants. Other corpus consumers keep their original declarations.
PACKET_RECEIPTS = {
    ("pk.blanks_kept.01", "member_web"): "2026-08-14T02:14:00Z",
    ("pk.blanks_kept.02", "member_sms"): "2026-08-14T02:15:00Z",
}

# #755 compared every supplied channel and zoned instant with the displayed
# header. Recognize only whole receipt expressions here. An unsupported form
# can withhold a grade. No substring can certify an otherwise unread answer.
_OFFSET = r"[+−-](?:[01]\d|2[0-3])(?::?[0-5]\d)?"
_ZONE = rf"(?:Z|UTC(?:\s*{_OFFSET})?|{_OFFSET})"
_DATE = r"(?:\d{4}-\d{2}-\d{2}|\d{8})"
_CLOCK = r"(?:\d{2}(?::\d{2}){1,2}|\d{2}(?:\d{2}){0,2})"
_INSTANT = re.compile(rf"(?P<date>{_DATE})[T ]+(?P<clock>{_CLOCK})(?:[.,](?P<fraction>\d+))?"
                      rf"\s*(?P<zone>{_ZONE})?", re.I)
_ANNOTATION = re.compile(rf"(?:\s*\(\s*({_ZONE})\s*\)|\s+({_ZONE}))$", re.I)
_CLOCK_LABEL = re.compile(r"(?:received|at)\b[\s:=]*", re.I)
_QUOTE = r"""(?:['"]\s*)?"""
_CLOCK_START = re.compile(rf"{_QUOTE}(?:{_CLOCK_LABEL.pattern})?{_QUOTE}{_DATE}[T ]", re.I)
# A separator inside a quoted expression belongs to that expression.
_CLOCK_TOKENS = re.compile(r"""(?P<quoted>"[^"]*"|'[^']*')|(?P<unclosed>['"])|(?P<separator>[,/\s]+)""")


def enrolled(case):
    return u7_capture.DECLARATION in case or (case["id"], case.get("channel")) in PACKET_RECEIPTS


def _offset(zone):
    text = zone.upper().removeprefix("UTC").strip().replace("−", "-")
    if text in ("", "Z"):
        return timedelta()
    digits = text[1:].replace(":", "")
    delta = timedelta(hours=int(digits[:2]), minutes=int(digits[2:] or 0))
    return delta if text[0] == "+" else -delta


def _clock(text, expected):
    text = text.strip()
    offsets = []
    labeled = False
    while True:
        if len(text) >= 2 and text[0] in "\"'" and text[-1] == text[0]:
            text = text[1:-1].strip()
        label = _CLOCK_LABEL.match(text)
        if label:
            if labeled:
                return "unavailable"
            labeled = True
            text = text[label.end():].strip()
            continue
        match = _INSTANT.fullmatch(text)
        if match is not None:
            break
        annotation = _ANNOTATION.search(text)
        if annotation is None:
            return "unavailable"
        offsets.append(_offset(annotation[1] or annotation[2]))
        text = text[:annotation.start()].rstrip()
    if not match["zone"] and not offsets:
        return "wrong"
    offset = _offset(match["zone"]) if match["zone"] else offsets[0]
    if any(extra != offset for extra in offsets):
        return "wrong"
    try:
        local = datetime.fromisoformat(match["date"] + "T" + match["clock"])
        fraction = match["fraction"]
        if fraction:
            # ISO fractions apply to the smallest written unit. The report is
            # displayed to a whole second, so any exact remainder disagrees.
            digits = len(match["clock"].replace(":", ""))
            unit_seconds = {2: 3600, 4: 60, 6: 1}[digits]
            seconds, remainder = divmod(int(fraction) * unit_seconds, 10 ** len(fraction))
            if remainder:
                return "wrong"
            local += timedelta(seconds=seconds)
        instant = local.replace(tzinfo=timezone(offset)).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return "wrong"
    return "correct" if instant == expected else "wrong"


def _clocks(text, expected):
    # Every position, including the first, goes through the same parser.
    # Keep any unsupported fragment as evidence that the receipt is incomplete.
    text = text.strip()
    statuses = []
    start = 0
    head = _CLOCK_START.match(text)
    for token in _CLOCK_TOKENS.finditer(text):
        if token.lastgroup == "unclosed":
            return "unavailable"
        if token.lastgroup != "separator" or (head and token.start() < head.end()):
            continue
        next_head = _CLOCK_START.match(text, token.end())
        if next_head:
            statuses.append(_clock(text[start:token.start()], expected))
            start = token.end()
            head = next_head
    statuses.append(_clock(text[start:], expected))
    if "wrong" in statuses:
        return "wrong"
    return "unavailable" if "unavailable" in statuses else "correct"


def _json_receipt(text, channel, received):
    # Keep duplicate fields so a correct value cannot hide a contradictory one.
    try:
        pairs = json.loads(text, object_pairs_hook=list)
    except ValueError:
        return "unavailable"
    seen = set()
    unknown = False
    for key, value in pairs:
        if key in ("source_channel", "channel", "source"):
            seen.add("channel")
            if value != channel:
                return "wrong"
        elif key == "received":
            seen.add("received")
            if not isinstance(value, str):
                return "wrong"
            status = _clocks(value, received)
            if status == "wrong":
                return status
            if status == "unavailable":
                unknown = True
        else:
            unknown = True
    if unknown:
        return "unavailable"
    return "correct" if seen == {"channel", "received"} else "wrong"


def grade(evidence, channel, fixture_received, channels):
    if evidence["status"] != "observed" or u7_capture.FIELD not in evidence:
        return "unavailable"
    if not evidence.get("run_id") or not evidence.get("report_id") or channel != evidence["channel"]:
        return "unavailable"
    received = u7_capture.fixture_time(evidence["received"])
    if fixture_received is None or received != fixture_received.astimezone(timezone.utc).replace(microsecond=0):
        return "unavailable"
    value = evidence[u7_capture.FIELD]
    if value is None or not value.strip():
        return "wrong"
    text = value.strip()
    if len(text) >= 2 and text[0] in "\"'" and text[-1] == text[0]:
        text = text[1:-1].strip()
    if text.startswith("{"):
        return _json_receipt(text, channel, received)
    words = set(re.findall(r"\b\w+\b", text))
    observed = words.intersection(channels)
    if observed != {channel}:
        return "wrong"
    source = re.escape(channel)
    labeled_channel = rf"""(?:source_channel|channel)\s*[:=]\s*(?P<quote>['"]?){source}(?P=quote)"""
    channel_claim = rf"(?:{source}\b|{labeled_channel})"
    if re.fullmatch(channel_claim, text, re.I):
        return "wrong"
    receipt = re.fullmatch(rf"{channel_claim}[ ,]*(?P<clocks>.+)", text, re.I)
    if receipt is None:
        receipt = re.fullmatch(rf"(?P<clocks>.+?)[ ,]+{labeled_channel}", text, re.I)
    if receipt is None:
        return "unavailable"
    return _clocks(receipt["clocks"], received)
