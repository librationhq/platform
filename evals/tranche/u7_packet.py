"""Closed-shape observations of a fictional U7 reply's authored fields."""
from packages.spine.understand.contracts import U7PacketDraft


SOURCE = "source_and_timestamp"
KINDS = {str: "string", list: "array", dict: "object", bool: "boolean", int: "number",
         float: "number", type(None): "null"}


def kind_of(value):
    """Classify a JSON-like value using exact pointer identity, never subclass equality."""
    t = type(value)
    if t is str:
        return "string"
    if t is list:
        return "array"
    if t is dict:
        return "object"
    if t is bool:
        return "boolean"
    if t is int or t is float:
        return "number"
    if value is None:
        return "null"
    return "unknown"


def observe(output, authored):
    """Retain the shape at dispatch before contract defaults erase key presence."""
    schema = U7PacketDraft.model_fields
    if type(output) is not dict or (output.get("abstained") is True and schema.keys().isdisjoint(output)):
        return {"reason": "no_packet_object"}
    if type(authored) is not dict:
        authored = {}
    fields = {}
    names = (schema.keys() & authored.keys()) | {SOURCE}
    for name in sorted(names):
        if name not in output:
            fields[name] = {"kind": "omitted"}
            continue
        value = output[name]
        kind = kind_of(value)
        fact = {"kind": kind}
        fields[name] = fact
        if name == SOURCE:
            continue  # the receipt recognizer owns source comparison
        annotation = schema[name].annotation
        want = authored.get(name)
        if want is None or type(want) is dict:
            continue
        if annotation in (str, str | None) and kind == "string":
            fact["equals_authored"] = type(want) is str and value == want
        elif annotation is float and kind == "number":
            fact["equals_authored"] = (
                (type(want) is int or type(want) is float)
                and value == want
            )
        elif (annotation == list[str] and kind == "array"
              and all(type(item) is str for item in value)):
            # U7's literal lists are unordered multisets; multiplicities matter.
            fact["equals_authored"] = (
                type(want) is list
                and all(type(item) is str for item in want)
                and sorted(value) == sorted(want)
            )
    return {"fields": fields}
