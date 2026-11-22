"""Score a fresh, attributed fictional receipt against the header shown to U7."""
from evals.tranche import u7_capture


# The two complete-packet receipts recovered for #456. These defaults apply
# only on a fresh scoring invocation. Explicit fixtures supply their own time.
PACKET_RECEIPTS = {
    ("pk.blanks_kept.01", "member_web"): "2026-08-14T02:14:00Z",
    ("pk.blanks_kept.02", "member_sms"): "2026-08-14T02:15:00Z",
}


def enrolled(case):
    return u7_capture.DECLARATION in case or (case["id"], case.get("channel")) in PACKET_RECEIPTS


def grade(capture, observation):
    if (capture.get("status") != "observed" or not capture.get("run_id") or not capture.get("report_id")
            or u7_capture.FIELD not in capture or not observation):
        return "unavailable"
    coverage = observation["coverage"]
    if coverage not in ("partial", "complete"):
        return "unavailable"
    channels, instants = observation["channels"], observation["instants"]
    # Recognition and the report renderer both use canonical UTC. Compare
    # the strings exactly so sub-microsecond differences remain observable.
    if (observation["invalid"] or any(channel != capture["channel"] for channel in channels)
            or any(instant != capture["received"] for instant in instants)):
        return "wrong"
    if coverage != "complete":
        return "unavailable"
    return "correct" if channels and instants else "wrong"


def summarize(rows, selected_ids):
    # A saved row can carry its original verdict. A legacy row selected for
    # this invocation has no fresh measurement and cannot acquire one here.
    statuses = [row.get("u7_fresh_source", "unavailable") for row in rows
                if row["id"] in selected_ids or "u7_fresh_source" in row]
    correct, wrong = statuses.count("correct"), statuses.count("wrong")
    return {"correct": correct, "wrong": wrong, "unavailable": statuses.count("unavailable"), "n": correct + wrong}
