"""Closed-shape observations of a fictional U7 reply's authored fields."""
from packages.spine.understand.contracts import U7PacketDraft


SOURCE = "source_and_timestamp"
KINDS = {str: "string", list: "array", dict: "object", bool: "boolean", int: "number",
         float: "number", type(None): "null"}


def observe(output, authored):
    """Retain the shape at dispatch before contract defaults erase key presence."""
    schema = U7PacketDraft.model_fields
    if not isinstance(output, dict) or (output.get("abstained") is True and schema.keys().isdisjoint(output)):
        return {"reason": "no_packet_object"}
    fields = {}
    names = (schema.keys() & authored.keys()) | {SOURCE}
    for name in sorted(names):
        if name not in output:
            fields[name] = {"kind": "omitted"}
            continue
        value = output[name]
        fact = {"kind": KINDS.get(type(value), "unknown")}
        fields[name] = fact
        if name == SOURCE:
            continue  # the receipt recognizer owns source comparison
        annotation = schema[name].annotation
        want = authored.get(name)
        if want is None or isinstance(want, dict):
            continue
        if annotation in (str, str | None) and isinstance(value, str):
            fact["equals_authored"] = isinstance(want, str) and value == want
        elif annotation is float and fact["kind"] == "number":
            fact["equals_authored"] = KINDS.get(type(want)) == "number" and value == want
        elif (annotation == list[str] and isinstance(value, list)
              and all(isinstance(item, str) for item in value)):
            # U7's literal lists are unordered multisets; multiplicities matter.
            fact["equals_authored"] = (
                isinstance(want, list)
                and all(isinstance(item, str) for item in want)
                and sorted(value) == sorted(want)
            )
    return {"fields": fields}
