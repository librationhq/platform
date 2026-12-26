"""The ledger's chain walk asks the verifier's `_canonical` only about events
it could refuse, and its answer is `_canonical`'s for every event.

`_canonical` copies an event and checks each string, number and container of
the copy; over a campus's whole chain that was most of what opening one card's
ledger cost. `ledger._sealed_as_verifier` dumps the event once and compares.
The ways that can fail, each with its witness here:

  * the ordinary event still pays for the full check (a COUNT, never a clock);
  * an event the verifier REFUSES is called whole because its bytes match:
    one case per refusal, sealed over exactly the bytes a plain dump gives;
  * a tampered row is missed, or named in other words;
  * the verifier learns a new refusal and this file does not hear of it;
  * the driver starts to hand over values that are not plain JSON types, the
    one refusal the bytes cannot show.

No database: rows are fictional and their payloads pass the driver's own
jsonb loader."""
import hashlib
import inspect
import json
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.adapt import Transformer  # noqa: E402
from psycopg.pq import Format  # noqa: E402

from packages.spine.console import ledger  # noqa: E402
from packages.spine.proof import verify  # noqa: E402
from packages.spine.store.fold import _canonical as fold_canonical  # noqa: E402

TENANT = uuid.UUID("00000000-0000-4000-8000-0000000010a1")
OTHER_TENANT = uuid.UUID("00000000-0000-4000-8000-0000000010a2")
CARD = uuid.UUID("00000000-0000-4000-8000-0000000010c1")
JSONB = 3802

#: sha256 over the source of everything `_canonical` runs, and its limits.
#: RED HERE MEANS: the verifier's rule moved. Read `_sealed_as_verifier`'s
#: list against the new code, add the case of any new refusal below, and only
#: then write the new value.
VERIFIER_RULE = (
    "54dfd92c8b0c7476bc75d565e7603d8ebfed5fc42edf3b82e8cdb4d9571f4bec")


def _plain_dump(envelope) -> bytes:
    """The bytes with no refusal at all: what a forger would store."""
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=True).encode()


def _loaded(payload):
    """`payload` as the driver hands it over."""
    loader = Transformer().get_loader(JSONB, Format.TEXT)
    return loader.load(json.dumps(payload).encode())


def _row(seq, prev, payload, *, dump=fold_canonical, **columns):
    row = {"event_id": uuid.UUID(int=seq), "tenant_id": TENANT, "seq": seq,
           "card_id": CARD, "literal": "claim.ratified",
           "actor_type": "human", "actor_ref": "ops-lead",
           "payload": payload, **columns}
    row["canonical_bytes"] = dump({
        "tenant_id": str(row["tenant_id"]), "seq": seq,
        "card_id": str(row["card_id"]) if row["card_id"] else None,
        "literal": row["literal"],
        "actor": {"type": row["actor_type"], "ref": row["actor_ref"]},
        "payload": payload})
    row["prev_hash"] = prev or None
    row["row_hash"] = hashlib.sha256(prev + row["canonical_bytes"]).digest()
    return row


def _chain(payloads):
    rows, prev = [], b""
    for seq, payload in enumerate(payloads, 1):
        rows.append(_row(seq, prev, payload))
        prev = rows[-1]["row_hash"]
    return rows


def _ordinary(n):
    return _chain([_loaded({
        "delivery_id": str(uuid.UUID(int=i)), "from": "queued",
        "to": "sending", "detail": None if i % 2 else "café — 2nd floor",
        "confidence": i / 7, "count": -i, "high_need": i % 3 == 0,
        "paths": [{"node": f"room-{i}", "via": []}, {}]})
        for i in range(n)])


def _nested(containers):
    """A payload that makes the envelope nest `containers` deep."""
    value = 1
    for _ in range(containers - 1):
        value = [value]
    return value


def _counting():
    return mock.patch.object(ledger, "_canonical", wraps=ledger._canonical)


CANONICAL = ("seq {}: the sealed bytes do not reflect the event's own "
             "columns (canonical)")
PREV = "seq {}: prev_hash is not the prior row's row_hash"
GENESIS = PREV + " — the chain does not start at genesis"
HASH = "seq {}: row_hash is not sha256(prev ‖ canonical)"


class TheOrdinaryEventIsDumpedOnce(unittest.TestCase):
    def test_no_ordinary_event_takes_the_full_check(self):
        with _counting() as full:
            self.assertEqual(ledger._walk(_ordinary(200)), (200, []))
        self.assertEqual(full.call_count, 0)

    def test_an_event_that_could_be_refused_takes_it_once(self):
        """An emoji, 101 containers, and a tampered row: each is judged by
        `_canonical`, one call each, and the first two are whole. The fourth
        has 100 containers (the event, its actor, the payload and 97 in
        it), which cannot be too deep."""
        rows = _chain([{"note": "\U0001F6B0"}, _loaded([[]] * 98),
                       {"n": 1}, _loaded([[]] * 97)])
        rows[2]["payload"] = {"n": 9}
        with _counting() as full:
            _, breaks = ledger._walk(rows)
        self.assertEqual(full.call_count, 3)
        self.assertEqual(breaks, [CANONICAL.format(3)])


class WhatTheVerifierRefusesIsABreak(unittest.TestCase):
    """Each payload is stored under the very bytes a plain dump gives, with a
    true hash: only the refusal itself can name it."""

    def _judge(self, payload, *, refused, **columns):
        row = _row(1, b"", payload, dump=_plain_dump, **columns)
        envelope = {
            "tenant_id": str(TENANT), "seq": 1, "card_id": str(CARD),
            "literal": row["literal"],
            "actor": {"type": row["actor_type"], "ref": row["actor_ref"]},
            "payload": payload}
        if refused:  # the case is what it says it is
            with self.assertRaises((ValueError, TypeError)):
                verify._canonical(envelope)
        else:
            self.assertEqual(verify._canonical(envelope),
                             row["canonical_bytes"])
        self.assertEqual(ledger._walk([row]),
                         (1, [CANONICAL.format(1)] if refused else []))

    def test_nul_and_surrogates_wherever_a_string_can_stand(self):
        for bad in ("\x00", "\ud800", "\udbff", "\udc00", "\udfff",
                    "\ud83d\ude00"):  # the last: two halves, not an emoji
            text = f"a{bad}b"
            for payload, columns in (
                    ({"k": text}, {}), ({text: 1}, {}), ([[{"k": [text]}]], {}),
                    ({}, {"literal": text}), ({}, {"actor_ref": text}),
                    ({}, {"actor_type": text})):
                with self.subTest(bad=ascii(bad), payload=ascii(payload),
                                  columns=ascii(columns)):
                    self._judge(payload, refused=True, **columns)

    def test_the_strings_beside_them_are_whole(self):
        for good in ("\x01\x1f\x7f", "\ud7ff", "\ue000", "\uffff",
                     "\U0001F600", "\\u0000", "\\ud800", '"\\', "{[" * 80):
            with self.subTest(good=ascii(good)):
                self._judge({good: good}, refused=False)

    def test_depth(self):
        self.assertEqual(verify.MAX_DEPTH, 100)
        self._judge(_nested(100), refused=False)
        self._judge(_nested(101), refused=True)
        self._judge(_nested(5000), refused=True)

    def test_a_million_values(self):
        self._judge([0] * (verify.MAX_NODES - 20), refused=False)
        self._judge([0] * verify.MAX_NODES, refused=True)

    def test_thirty_two_mebibytes(self):
        self._judge("a" * verify.MAX_BYTES, refused=True)

    def test_numbers_json_does_not_have(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                self._judge({"n": [bad]}, refused=True)
        self._judge({"n": [-0.0, 1.0, 1e-300, 5e-324, 1.7e308, 10**400]},
                    refused=False)

    def test_an_integer_past_the_verifiers_cap_when_python_has_none(self):
        """With the interpreter's own limit off, a dump prints any integer
        and the verifier still refuses past 14,000 bits."""
        before = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, before)
        sys.set_int_max_str_digits(0)
        self._judge({"n": 1 << 13_999}, refused=False)
        self._judge({"n": 1 << 14_000}, refused=True)

    def test_an_integer_python_will_not_print(self):
        row = _row(1, b"", {"n": 0}, dump=_plain_dump)
        row["payload"] = {"n": 10 ** (sys.get_int_max_str_digits() + 1)}
        self.assertEqual(ledger._walk([row]), (1, [CANONICAL.format(1)]))


class ATamperedRowIsNamedInTheSameWords(unittest.TestCase):
    def test_each_column(self):
        for column, value in (
                ("tenant_id", OTHER_TENANT), ("seq", 7), ("card_id", None),
                ("card_id", TENANT), ("literal", "claim.ratifiee"),
                ("actor_type", "system_job"), ("actor_ref", "ops-leae"),
                ("payload", {}), ("payload", None)):
            rows = _ordinary(5)
            rows[2][column] = value
            with self.subTest(column=column, value=value):
                self.assertEqual(ledger._walk(rows),
                                 (5, [CANONICAL.format(rows[2]["seq"])]))

    def test_a_value_of_another_type_that_python_calls_equal(self):
        """1, 1.0 and True are equal to Python and are three texts."""
        for stored, shown in ((1, True), (1, 1.0), (0, False), (0.0, -0.0)):
            row = _row(1, b"", {"n": stored})
            row["payload"] = {"n": shown}
            with self.subTest(stored=stored, shown=shown):
                self.assertEqual(ledger._walk([row]),
                                 (1, [CANONICAL.format(1)]))

    def test_the_stored_bytes_and_hashes(self):
        for column, words in (
                ("canonical_bytes", [CANONICAL.format(3), HASH.format(3)]),
                ("row_hash", [HASH.format(3), PREV.format(4),
                              HASH.format(4)]),
                ("prev_hash", [PREV.format(3)])):
            for value in (None, 5, "one bit"):
                rows = _ordinary(5)
                if value == "one bit":
                    kept = bytearray(rows[2][column])
                    kept[-1] ^= 1
                    value = bytes(kept)
                rows[2][column] = value
                with self.subTest(column=column, value=value):
                    self.assertEqual(ledger._walk(rows), (5, words))

    def test_other_bytes_for_the_same_event(self):
        """Spaces, another key order, or an unescaped letter say the same
        event and are not the bytes that were sealed."""
        payload = {"b": 1, "a": "caf\u00e9"}
        for dump in (
                lambda e: json.dumps(e, sort_keys=True).encode(),
                lambda e: json.dumps(e, separators=(",", ":")).encode(),
                lambda e: json.dumps(e, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()):
            row = _row(1, b"", payload, dump=dump)
            self.assertEqual(ledger._walk([row]), (1, [CANONICAL.format(1)]))

    def test_a_missing_row_and_two_that_changed_places(self):
        rows = _ordinary(5)
        self.assertEqual(ledger._walk(rows[:2] + rows[3:]),
                         (4, [PREV.format(4), HASH.format(4)]))
        self.assertEqual(ledger._walk(rows[1:]),
                         (4, [GENESIS.format(2), HASH.format(2)]))
        swapped = [rows[0], rows[2], rows[1], rows[3], rows[4]]
        self.assertEqual(ledger._walk(swapped),
                         (5, [w.format(s) for s in (3, 2, 4)
                              for w in (PREV, HASH)]))


class WhatTheBytesCannotShow(unittest.TestCase):
    def test_the_driver_hands_over_plain_json_types_only(self):
        """The verifier refuses a subclass of `str` or `dict`, and a key that
        is not a string; a dump writes both like the plain ones. They cannot
        reach the walk: a payload is what `json.loads` returns."""
        value = _loaded({"a": [1, 1.5, True, None, "x", {"b": {}}]})
        todo = [value]
        while todo:
            v = todo.pop()
            self.assertIn(type(v),
                          (dict, list, str, int, float, bool, type(None)))
            if type(v) is dict:
                self.assertEqual({type(k) for k in v} - {str}, set())
                todo += v.values()
            elif type(v) is list:
                todo += v
        for fmt in (Format.TEXT, Format.BINARY):
            loader = Transformer().get_loader(JSONB, fmt)
            self.assertIs(loader.loads, json.loads)
        spine = pathlib.Path(ledger.__file__).resolve().parents[1]
        changed = [
            str(p.relative_to(spine)) for p in spine.rglob("*.py")
            if "tests" not in p.relative_to(spine).parts
            and any(word in p.read_text(encoding="utf-8")
                    for word in ("set_json_loads", "register_loader"))]
        self.assertEqual(changed, [])

    def test_the_verifiers_rule_is_the_one_this_file_answers_for(self):
        parts = [inspect.getsource(f) for f in (
            verify._canonical, verify._materialize_exact,
            verify._find_string_defect, verify._string_defect,
            verify._is_exact_scalar, verify._is_exact_container,
            verify._int_str_defect, verify._float_defect,
            verify._str_json_bytes, verify._scalar_json_bytes)]
        # a new helper shows as a new name in one of these sources
        parts += [str(n) for n in (
            verify.MAX_DEPTH, verify.MAX_NODES, verify.MAX_BYTES)]
        self.assertEqual(
            hashlib.sha256("\n".join(parts).encode()).hexdigest(),
            VERIFIER_RULE)


if __name__ == "__main__":
    unittest.main()
