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
_INSTANT = re.compile(
    rf"(?P<date>\d{{4}}-\d{{2}}-\d{{2}}|\d{{8}})[T ]+"
    rf"(?P<clock>\d{{2}}(?::?\d{{2}}){{0,2}}(?:[.,]\d+)?)\s*(?P<zone>{_ZONE})?", re.I)
_ANNOTATION = re.compile(rf"(?:\s*\(\s*({_ZONE})\s*\)|\s+({_ZONE}))$", re.I)
_NEXT_CLOCK = re.compile(r"""[,/ ]+\s*(?=['"]?(?:\d{4}-\d{2}-\d{2}|\d{8})[T ])""", re.I)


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
    while True:
        core = text[1:-1] if len(text) >= 2 and text[0] in "\"'" and text[-1] == text[0] else text
        match = _INSTANT.fullmatch(core)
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
    # fromisoformat truncates fractions below a microsecond. A nonzero
    # remainder still disagrees with a whole displayed second.
    if re.search(r"[.,]\d{6}\d*[1-9]", match["clock"]):
        return "wrong"
    try:
        local = datetime.fromisoformat(match["date"] + "T" + match["clock"])
        instant = local.replace(tzinfo=timezone(offset)).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return "wrong"
    return "correct" if instant == expected else "wrong"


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
            status = _clock(value, received)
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
    receipt = re.fullmatch(rf"(?:{source}\b|{labeled_channel})[ ,]*(?:(?:received|at)\b[ :=]*)?(?P<clocks>.+)",
                           text, re.I)
    if receipt is None:
        receipt = re.fullmatch(rf"received\s*[:=]\s*(?P<clocks>.+?)[ ,]+{labeled_channel}", text, re.I)
    if receipt is None or text == channel:
        return "wrong" if text == channel else "unavailable"
    statuses = [_clock(part, received) for part in _NEXT_CLOCK.split(receipt["clocks"])]
    if "wrong" in statuses:
        return "wrong"
    return "unavailable" if "unavailable" in statuses else "correct"
