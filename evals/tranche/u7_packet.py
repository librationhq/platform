"""Closed-shape observations of the fictional corpus's authored U7 fields."""

# Fields actually authored in the corpus. The source receipt is observed
# separately for its semantic content; its raw JSON kind is recorded here.
TEXT_FIELDS = {"issue_description", "location_or_asset", "recommended_first_action"}
LIST_FIELDS = {"affected", "missing_information"}
HUMAN_FIELDS = {"responsible_team", "priority"}
SOURCE = "source_and_timestamp"
KINDS = {str: "string", list: "array", dict: "object", bool: "boolean", int: "number",
         float: "number", type(None): "null"}


def observe(output, authored):
    """Retain the shape at dispatch before contract defaults erase key presence."""
    if not isinstance(output, dict) or output.get("abstained") is True:
        return {"reason": "no_packet_object"}
    fields = {}
    names = ((TEXT_FIELDS | LIST_FIELDS | HUMAN_FIELDS) & authored.keys()) | {SOURCE}
    for name in sorted(names):
        if name not in output:
            fields[name] = {"kind": "omitted"}
            continue
        value = output[name]
        fact = {"kind": KINDS.get(type(value), "unknown")}
        want = authored.get(name)
        if name in TEXT_FIELDS and isinstance(want, str) and isinstance(value, str):
            fact["equals_authored"] = value == want
        elif (name in LIST_FIELDS and isinstance(want, list) and isinstance(value, list)
              and all(isinstance(item, str) for item in want)
              and all(isinstance(item, str) for item in value)):
            # U7's literal lists are unordered multisets; multiplicities matter.
            fact["equals_authored"] = sorted(value) == sorted(want)
        fields[name] = fact
    return {"fields": fields}
