"""Measure the U7 receipt on a newly acquired fictional report and run."""
from evals.tranche import u7_capture


FIELD = "u7_fresh_source"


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


def summarize(rows, enrolled_ids):
    results = [row.get(FIELD) for row in rows if row["id"] in enrolled_ids or FIELD in row]
    if not results:
        return None
    correct, wrong = results.count("correct"), results.count("wrong")
    measured = correct + wrong
    return {"n": measured, "correct": correct, "wrong": wrong, "unavailable": len(results) - measured}
