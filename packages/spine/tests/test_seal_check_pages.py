"""The worker's own check before it closes a card (`verify_export_for_terminal_seal`)
writes, hashes and parses the campus chain a page of rows at a time, and lets go
of each form of the chain as the next one is made. It kept them all to the end,
though nobody read them again.

What may NOT change is the answer. The whole-file way, spelled out in
`_whole_file_way`, is the reference: the same verdict, the same words, the same
sha256, the same proved selections, the same exception, wherever a page is cut.

No database: the rows come from a stand-in cursor. No openssl: a rule on the
token's text stands for it, the same rule on both sides.
"""
from __future__ import annotations

import base64
import gc
import hashlib
import json
import random
import tracemalloc
import unittest
import uuid
import weakref
from unittest import mock

from packages.spine.proof import export as proof_export
from packages.spine.proof import verify as proof_verify
from packages.spine.store.anchor import tenant_root
from packages.spine.store.merkle import leaf_hash, merkle_root

TENANT = "11111111-1111-4111-8111-111111111111"
CARDS = tuple(f"{n:08d}-2222-4222-8222-222222222222" for n in (1, 2, 3))
CA = b"-----BEGIN CERTIFICATE-----\nFICTIONAL\n-----END CERTIFICATE-----\n"
GOOD = base64.b64encode(b"good fictional token").decode()
BAD = base64.b64encode(b"evil fictional token").decode()
PAGE_ROWS = (1, 2, 3, 4, 7, 500)

AWKWARD = {
    "text": "caf\u00e9 \U0001f600 \"q\" \\ / line\nbreak\r\n\ttab \x7f \u2028\u2029",
    "looks like a page": "\n  ]\n}", "and a start": '{\n  "events": [',
    "": "", "empty": [{}, [], [[]], {"a": {}}],
    "whole": [0, -1, 2**63, -(10**40), 10**400],
    "floats": [1.0, -0.0, 0.1, 1e300, 5e-324, 1e16, 123456789.123456789],
    "words": [None, True, False], "z": {"b": 1, "a": {"d": [1, {"c": 2}]}},
}


def _nested(depth: int):
    value = 1
    for n in range(depth):
        value = [value] if n % 2 else {"d": value}
    return value


def _campus(count: int, *, payload=lambda seq: {"n": seq}):
    """A valid fictional campus as the driver's rows: events that go round
    three cards, so any page size cuts inside a card; leaves; checkpoints.
    Each card starts with its route, and every fifth event selects a class by
    that route: the selections the check gives back."""
    ids = random.Random(7)
    events, prev = [], b""
    for seq in range(1, count + 1):
        literal, actor, body = "notice.dispatched", "system_job", payload(seq)
        if seq <= 3:
            literal, body = "route.resolved", {
                "issue_class": "plumbing.leak", "issue_class_run": "run-1"}
        elif seq % 5 == 0:
            literal, actor, body = "verification.class_selected", "human", {
                "class": "operator_attestation", "leaf_source": "machine",
                "leaf_proof_version": 1, "leaf": "plumbing.leak",
                "leaf_seq": (seq - 1) % 3 + 1, "issue_class_run": "run-1"}
        card = CARDS[seq % 3]
        canon = json.dumps({
            "tenant_id": TENANT, "seq": seq, "card_id": card,
            "literal": literal,
            "actor": {"type": actor, "ref": "fictional.worker"},
            "payload": body}, sort_keys=True, separators=(",", ":"),
            ensure_ascii=True).encode()
        row_hash = hashlib.sha256(prev + canon).digest()
        events.append((
            str(uuid.UUID(int=ids.getrandbits(128), version=4)), TENANT, seq,
            card, literal, actor, "fictional.worker", body, canon,
            prev or None, row_hash))
        prev = row_hash
    leaves, checkpoints = [], []
    for card in CARDS:
        own = [e for e in events if e[3] == card]
        if own:
            hashes = [leaf_hash(e[10]) for e in own]
            leaves += [(card, e[0], h) for e, h in zip(own, hashes)]
            checkpoints.append((card.replace("2222", "3333"),
                                merkle_root(hashes), GOOD,
                                own[0][2], own[-1][2]))
    checkpoints.append(("99999999-3333-4333-8333-333333333333",
                        tenant_root([e[10] for e in events]), GOOD, 1, count))
    return events, leaves, checkpoints


class _Cursor:
    """Hands the rows out and keeps none of them."""

    def __init__(self, make_rows):
        self._make_rows, self._rows = make_rows, []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        if "current_tenant" in sql:
            self._rows = [(TENANT,)]
            return
        if "spine.card_merkle m JOIN spine.events e" in sql:
            events, leaves, _checkpoints = self._make_rows()
            own = {row[0] for row in events if row[3] == params[2]}
            self._rows = [(1,) for row in leaves
                          if row[0] == params[1] and row[1] in own][:1]
            return
        table = next(n for n, name in enumerate(
            ("spine.events", "spine.card_merkle", "spine.checkpoints"))
            if f"FROM {name} " in " ".join(sql.split()))
        self._rows = list(self._make_rows()[table])
        if table == 0:
            self._rows.sort(key=lambda row: (row[2], row[0]))
        if "CROSS JOIN LATERAL" in sql:  # what an export counts, nothing cut away
            self._rows = [(r[3], *r[4:8], 1) for r in self._rows]
        elif "row_number() OVER" in sql:
            self._rows = [(1,)]  # one stretch, all of them
        elif "SELECT count(*)" in sql:
            self._rows = [(len(self._rows),)]
        elif "ORDER BY seq DESC" in sql:  # a page, from the newest back
            if "(seq, event_id) < (%s, %s)" in sql:
                self._rows = [r for r in self._rows if (r[2], r[0]) < params[1:]]
            self._rows = self._rows[::-1][:int(sql.rpartition("LIMIT ")[2])]
        elif "card_id = %s LIMIT 1" in sql:
            self._rows = [(1,) for r in self._rows if r[3] == params[1]][:1]
        elif "LIMIT 1" in sql:
            self._rows = self._rows[:1]

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        rows, self._rows = self._rows, []
        return rows


class _Conn:
    def __init__(self, make_rows):
        self._make_rows = make_rows

    def cursor(self):
        return _Cursor(self._make_rows)


def _whole_file_way(conn, card):
    """The check with every form of the chain whole and kept: the reference."""
    _card, events, card_merkle, checkpoints = proof_export._read_chain_rows(
        conn.cursor(), tenant_id=TENANT, card_id=card)
    data = (json.dumps({
        "format_version": proof_verify.FORMAT_VERSION, "events": events,
        "card_merkle": card_merkle, "checkpoints": checkpoints,
    }, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("utf-8")
    bundle = proof_export.parse_export_bytes(data)
    verdict = proof_verify.verify_export(bundle, trusted_ca_pem=CA)
    selections = {
        (e["card_id"], e["event_id"]) for e in bundle["events"]
        if e["literal"] == "verification.class_selected"
        and e["payload"].get("leaf_proof_version") == 1} if verdict.ok else set()
    return verdict, hashlib.sha256(data).hexdigest(), selections


def _by_pages(conn, card):
    return proof_export.verify_export_for_terminal_seal(
        conn, tenant_id=TENANT, card_id=card, trusted_ca_pem=CA)


def _answer(way, rows, card=CARDS[1]):
    try:
        verdict, sha, selections = way(_Conn(lambda: rows), card)
    except Exception as exc:  # noqa: BLE001 — a refusal's words are compared
        return type(exc).__name__, str(exc)
    return verdict.ok, verdict.failed_layer, verdict.detail, sha, selections


def _event(rows, n, **changed):
    names = ("event_id", "tenant_id", "seq", "card_id", "literal",
             "actor_type", "actor_ref", "payload", "canonical_bytes",
             "prev_hash", "row_hash")
    row = dict(zip(names, rows[0][n]))
    rows[0][n] = tuple({**row, **changed}[k] for k in names)


class TheAnswerIsTheWholeFiles(unittest.TestCase):
    def setUp(self):
        for name, stand_in in (
                ("_token_refusal", lambda token, *_: None
                 if token.startswith(b"good") else "ts-verify failed"),
                ("_gen_time", lambda *_: None)):
            patcher = mock.patch.object(proof_verify, name, stand_in)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _same(self, rows, card=CARDS[1]):
        expected = _answer(_whole_file_way, rows, card)
        for size in PAGE_ROWS:
            with self.subTest(page_rows=size), \
                    mock.patch.object(proof_export, "_PAGE_ROWS", size):
                self.assertEqual(_answer(_by_pages, rows, card), expected)
        return expected

    def test_a_sound_campus_is_accepted_with_the_same_hash_and_selections(self):
        for count in (1, 2, 3, 4, 6, 7, 8, 14, 30):
            with self.subTest(events=count):
                rows = _campus(count, payload=lambda seq: AWKWARD)
                answer = self._same(rows, rows[0][0][3])
                self.assertIs(answer[0], True, answer)
                self.assertEqual(len(answer[4]), count // 5)

    def test_a_damaged_campus_is_refused_in_the_same_words(self):
        def drop(table, n):
            return lambda rows: rows[table].pop(n)

        def token(value):
            def damage(rows):
                k, root, _t, first, last = rows[2][1]
                rows[2][1] = (k, root, value, first, last)
            return damage

        def payload(value, *at):
            def damage(rows):
                for n in at:
                    _event(rows, n, payload={"n": value})
            return damage

        damages = {
            "a broken row hash": lambda rows: _event(rows, 8, row_hash=b"x" * 32),
            "a short row hash": lambda rows: _event(rows, 8, row_hash=b"x"),
            "changed canonical bytes":
                lambda rows: _event(rows, 5, canonical_bytes=b"{}"),
            "a changed payload": payload("other", 6),
            "two changed payloads": payload("other", 3, 12),
            "an event missing in the middle": drop(0, 7),
            "the first event missing": drop(0, 0),
            "the last event missing": drop(0, -1),
            # the table's UNIQUE (tenant_id, seq) forbids it; no page may hide it
            "two events of one seq": lambda rows: rows[0].insert(
                5, (CARDS[0], *rows[0][4][1:])),
            "a leaf missing": drop(1, 3),
            "a checkpoint missing": drop(2, 0),
            "a refused token": token(BAD),
            "no token": token(None),
            "a token that is no base64": token("%%%"),
            "infinity": payload(float("inf"), 9),
            "not a number, then infinity":
                lambda rows: (payload(float("nan"), 2)(rows),
                              payload(float("inf"), 11)(rows)),
            "nested to the limit": payload(_nested(95), 4),
            "nested past it": payload(_nested(120), 4),
            "an integer json does not write": payload(10**5000, 4),
            "a surrogate": payload("\ud800", 4),
            "a NUL, then a surrogate":
                lambda rows: (payload("\x00", 2)(rows),
                              payload("\ud800", 11)(rows)),
            # today the file is written whole BEFORE any of it is parsed
            "a surrogate, then an integer json does not write":
                lambda rows: (payload("\ud800", 1)(rows),
                              payload(10**5000, 12)(rows)),
            "no checkpoint": lambda rows: rows[2].clear(),
        }
        heard = {}
        for name, damage in damages.items():
            with self.subTest(damage=name):
                rows = _campus(14)
                damage(rows)
                heard[name] = self._same(rows)
        self.assertEqual([n for n, a in heard.items() if a[0] is True], [])
        self.assertIn("surrogate", heard["a surrogate"][1])
        self.assertIn(
            "digits",
            heard["a surrogate, then an integer json does not write"][1])
        # the damages reach different refusals, or the comparison is empty
        self.assertGreaterEqual(len({a[:2] for a in heard.values()}), 8, heard)
        self.assertEqual(
            self._same(_campus(14), "44444444-2222-4222-8222-222222222222")[0],
            "ValueError")

    def test_a_file_nested_past_the_parser_is_refused_as_too_deep(self):
        """`json` gives up after tens of thousands of levels (its C stack); a
        value that says so stands for them, for both ways."""
        loads = json.loads

        def parser(data):
            if "past the parser" in (data if type(data) is str
                                     else data.decode()):
                raise RecursionError("fictional")
            return loads(data)

        for n in (0, 6, 13):
            with self.subTest(event=n), \
                    mock.patch.object(proof_export.json, "loads", parser):
                rows = _campus(14)
                _event(rows, n, payload={"n": "past the parser"})
                answer = self._same(rows)
                self.assertEqual(answer[1], "unusable")
                self.assertIn("arrays and objects deep", answer[2])

    def test_the_verifiers_limits_fire_in_the_same_words(self):
        rows = _campus(30, payload=lambda seq: AWKWARD)
        for name, limits in (("MAX_BYTES", range(2_000, 100_000, 7_000)),
                             ("MAX_NODES", range(100, 4_000, 300))):
            heard = set()
            for limit in limits:
                with self.subTest(**{name: limit}), \
                        mock.patch.object(proof_verify, name, limit):
                    heard.add(self._same(rows)[0])
            self.assertEqual(heard, {True, False}, name)

    def test_a_page_holds_what_parsing_the_file_gives(self):
        """Types, key order and signs too: `repr` shows them, `==` does not."""
        rows = _campus(14, payload=lambda seq: AWKWARD)

        def export():
            events, card_merkle, checkpoints = proof_export._read_chain_snapshot(
                _Conn(lambda: rows), tenant_id=TENANT,
                card_id=CARDS[1])
            return {"format_version": 2, "events": events,
                    "card_merkle": card_merkle, "checkpoints": checkpoints}

        whole = proof_export.serialize_export_bytes(export())
        for size in PAGE_ROWS:
            with self.subTest(page_rows=size), \
                    mock.patch.object(proof_export, "_PAGE_ROWS", size):
                pages, sha = proof_export._write_pages(export())
                self.assertEqual(sha, hashlib.sha256(whole).hexdigest())
                self.assertEqual(
                    repr(proof_export.parse_export_bytes(pages)),
                    repr(proof_export.parse_export_bytes(whole)))


class _Payload(dict):
    """A payload that can be watched."""

    __slots__ = ("__weakref__",)


class NothingIsKeptThatNobodyReads(unittest.TestCase):
    """Counts of what is alive, never a clock and never the process's size."""

    EVENTS = 3_000

    def _rows(self):
        return _campus(self.EVENTS, payload=lambda seq: _Payload(
            n=seq, note=f"fictional note {seq} " * 12))

    def _run(self, make_rows, verify):
        with mock.patch.object(proof_export, "verify_export", verify):
            return _by_pages(_Conn(make_rows), CARDS[1])

    def test_the_rows_are_gone_when_the_verifier_starts(self):
        watched, alive = [], []

        def make_rows():
            rows = self._rows()  # anew for each statement: watch the first
            if not watched:
                watched.extend(weakref.ref(e[7]) for e in rows[0]
                               if type(e[7]) is _Payload)
            return rows

        def verify(bundle, **_):
            gc.collect()
            self.assertEqual(len(bundle["events"]), self.EVENTS)
            alive.append(sum(ref() is not None for ref in watched))
            return proof_verify.VerifyResult(False, "chain", "fictional")

        self._run(make_rows, verify)
        self.assertGreater(len(watched), self.EVENTS // 2)
        self.assertEqual(alive, [0])

    def test_no_page_is_longer_than_its_rows(self):
        sizes, dumps = [], json.dumps

        def counting(value, **how):
            if type(value) is dict and set(value) & {"events", "card_merkle",
                                                     "checkpoints"}:
                sizes.append(sum(len(rows) for rows in value.values()
                                 if type(rows) is list))
            return dumps(value, **how)

        with mock.patch.object(proof_export.json, "dumps", counting):
            self._run(self._rows, lambda bundle, **_: proof_verify.VerifyResult(
                False, "chain", "fictional"))
        self.assertEqual(sum(sizes), 2 * self.EVENTS + 4)
        self.assertLessEqual(max(sizes), 500)

    def test_the_verifier_starts_beside_one_copy_of_the_chain(self):
        """Bytes Python holds (tracemalloc), against the parsed bundle alone:
        2.3 times it when the file was whole, and 3.0 at the worst moment."""
        rows = self._rows()
        self._run(lambda: rows, lambda bundle, **_: proof_verify.VerifyResult(
            False, "chain", "fictional"))  # warm: imports, caches
        held = {}

        def verify(bundle, **_):
            gc.collect()
            held["with"], held["peak"] = tracemalloc.get_traced_memory()
            return proof_verify.VerifyResult(False, "chain", "fictional")

        whole = proof_export.serialize_export_bytes({
            "format_version": 2, **dict(zip(
                ("events", "card_merkle", "checkpoints"),
                proof_export._read_chain_snapshot(
                    _Conn(lambda: rows), tenant_id=TENANT,
                    card_id=CARDS[1])))})
        tracemalloc.start()
        self.addCleanup(tracemalloc.stop)
        alone = proof_export.parse_export_bytes(whole)
        gc.collect()
        parsed = tracemalloc.get_traced_memory()[0]
        del alone
        gc.collect()
        before = tracemalloc.get_traced_memory()[0]
        tracemalloc.reset_peak()
        self._run(lambda: rows, verify)
        self.assertLess((held["with"] - before) / parsed, 1.3)
        self.assertLess((held["peak"] - before) / parsed, 2.0)


if __name__ == "__main__":
    unittest.main()
