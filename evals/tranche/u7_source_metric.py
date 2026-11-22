"""Measure the U7 receipt on a newly acquired fictional report and run."""
from evals.tranche import u7_capture


FIELD = "u7_fresh_source"
ENROLLED = "u7_source_enrolled"


def measure(capture, observation):
    if (capture.get("status") != "observed" or u7_capture.FIELD not in capture
            or not capture.get("report_id") or not capture.get("run_id")):
        return "unavailable"
    coverage = observation["coverage"]
    if coverage not in ("complete", "partial"):
        return "unavailable"
    channels = observation["channels"]
    instants = observation["instants"]
    # The renderer and recognizer both emit canonical UTC. Text comparison
    # preserves every decimal place of an asserted instant.
    if (observation["invalid"] or any(channel != capture["channel"] for channel in channels)
            or any(instant != capture["received"] for instant in instants)):
        return "wrong"
    if coverage == "partial":
        return "unavailable"
    return "correct" if channels and instants else "wrong"


def _enrolled(row):
    marker = row.get(ENROLLED)
    if isinstance(marker, bool):
        return marker
    # Before the marker, only enrolled rows received a capture or a measurement.
    # Their absence on an older row does not establish when that row was written.
    capture = row.get("u7_source_capture")
    if isinstance(capture, dict) and capture.get("status") in ("observed", "unavailable"):
        return True
    if row.get(FIELD) in ("correct", "wrong", "unavailable"):
        return True
    return None


def add_summary(checkpoint):
    counts = {"correct": 0, "wrong": 0, "unavailable": 0}
    unknown = 0
    for row in checkpoint["results"]:
        enrolled = _enrolled(row)
        if enrolled is None:
            unknown += 1
        elif enrolled:
            result = row.get(FIELD)
            counts[result if result in ("correct", "wrong") else "unavailable"] += 1
    if unknown:
        counts["enrollment_unknown"] = unknown
    if any(counts.values()):
        checkpoint[FIELD] = {"n": counts["correct"] + counts["wrong"], **counts}
