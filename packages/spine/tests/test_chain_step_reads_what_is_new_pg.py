"""The chain step (`worker._seal`) is sent what is new of a campus's record, not
its whole history, and still refuses to sign over a rewritten one.

  * an idle beat, and one that seals a card, read no more rows on a campus
    with three times the history (where every beat reads every event, this
    fails by the difference);
  * what the step remembers equals, after every kind of new row and every kind
    of damage at rest, what the definitions give on the rows as stored;
  * damage after a green beat is refused in the same beat, before and after a
    restart, and signing goes on once it is repaired;
  * and it is refused while other cards move, in every beat until it is
    repaired: the rows are asked, whatever the change left behind;
  * the server and the worker hash the same bytes, different histories have
    different hashes, and what the reading of the whole history refuses, the
    step refuses too;
  * a signed row with no token is named in the log by a step that owes a row;
  * the step's questions run with a fixed search path, and the session keeps
    its own;
  * a row at the lowest or the highest seq or id is read like any other, and a
    row that is on no page stops the signing;
  * a row another worker signed late is told from a rewrite;
  * a step that ended half way leaves no memory behind.

Fictional campuses, a local test authority, one real PostgreSQL."""
import hashlib
import itertools
import json
import pathlib
import random
import shutil
import sys
import tempfile
import unittest
import uuid
from contextlib import nullcontext
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.store import anchor  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tenancy import TenancyContextError  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_chain_step_history_has_one_reading import (  # noqa: E402
    i4, i8, pairs)
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

REFUSED = "ValueError: the chain no longer matches checkpoint "


class _Counting(psycopg.Cursor):
    rows = 0

    def execute(self, *a, **k):
        r = super().execute(*a, **k)
        if self.description is not None:
            _Counting.rows += self.rowcount
        return r


class _CountingServer(psycopg.ServerCursor):
    def __next__(self):
        row = super().__next__()
        _Counting.rows += 1
        return row


class TheChainStepReadsWhatIsNew(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        tsa = tempfile.mkdtemp(prefix="libration-chain-step-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        cls.sign = staticmethod(worker.assemble_signer(
            {"SPINE_LOCAL_TSA_DIR": tsa})[0])
        cls.ca = (pathlib.Path(tsa) / "ca.crt").read_bytes()

    def setUp(self):
        self.tenant = str(uuid.uuid4())
        self.su = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.su.close)
        self.su.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s,%s,'Chain Step Campus (synthetic)',true)",
            (self.tenant, f"chain-step-{self.tenant[:8]}"))
        self.su.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self._connect()

    def _connect(self):
        """The worker's connection: a new session."""
        self.conn = psycopg.connect(
            db_util.DSN, autocommit=True, options="-c role=spine_app",
            cursor_factory=_Counting)
        self.conn.server_cursor_factory = _CountingServer
        self.addCleanup(self.conn.close)
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                          (self.tenant,))

    def _card(self, *, at_the_gate=False, events=1):
        card = self.su.execute(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
            "VALUES (%s,%s,%s,%s,'none') RETURNING card_id::text",
            (self.tenant, *(("active", "verified_resolved", "protect_complete")
                            if at_the_gate else ("triaged", "none", "none")))
        ).fetchone()[0]
        self._stage(card, events)
        return card

    def _stage(self, card, events=1):
        literal, payload = (
            ("understand.pipeline_completed", {"degraded": False, "_actor": {
                "type": "ai_run", "ref": "understand.pipeline"}})
            if card else ("degrade.entered", {"scope": "fictional", "_actor": {
                "type": "system_job", "ref": "degrade"}}))
        with self.su.cursor() as cur:
            cur.executemany(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
                "payload) VALUES (%s,%s,%s,%s)",
                [(self.tenant, card, literal, json.dumps(payload))] * events)

    def _seal(self):
        """The chain step alone: (its report or its refusal, the rows it read)."""
        before = _Counting.rows
        try:
            out = worker._seal(self.conn, tenant_id=self.tenant, sign=self.sign,
                               trusted_ca_pem=self.ca)
        except worker._Partial as exc:
            out = str(exc)
        return out, _Counting.rows - before

    def _beat(self):
        """One beat, and the rows the chain step read in it, the trailing one
        after a seal included."""
        rows, real = [0], worker._seal

        def counted(*a, **k):
            before = _Counting.rows
            try:
                return real(*a, **k)
            finally:
                rows[0] += _Counting.rows - before
        with mock.patch.object(worker, "_seal", counted):
            out = worker.beat(self.conn, tenant_id=self.tenant, sign=self.sign,
                              trusted_ca_pem=self.ca)
        return out, rows[0]

    def _at_rest(self, table, sql, *args):
        """A change past the append-only guard, by the database's owner."""
        with self.su.transaction():
            self.su.execute(f"ALTER TABLE spine.{table} DISABLE TRIGGER {table}_insert_only")
            self.su.execute(sql, args)
            self.su.execute(f"ALTER TABLE spine.{table} ENABLE ALWAYS TRIGGER {table}_insert_only")

    def _signed(self):
        return self.su.execute("SELECT count(*) FROM spine.checkpoints WHERE "
                               "tenant_id = %s", (self.tenant,)).fetchone()[0]

    # ── what it costs ────────────────────────────────────────────────────
    def test_an_idle_beat_reads_no_more_rows_when_the_history_is_longer(self):
        cards = [self._card(events=100) for _ in range(4)]
        read = {}
        for events in (400, 1200):
            for c in cards:
                self._stage(c, (events - 400) // 4)
            self._seal()
            out, read[events] = self._seal()
            self.assertEqual((out["sealed"], out["anchored"]), (0, 0))
            self.assertNotIn("tenant_anchored", out)
        self.assertLessEqual(read[1200] - read[400], 20, read)

    def test_a_beat_that_seals_a_card_reads_no_more_rows_either(self):
        cards = [self._card(events=100) for _ in range(4)]
        read = {}
        for events in (400, 1200):
            for c in cards:
                self._stage(c, (events - 400) // 4)
            self._beat()
            self._card(at_the_gate=True)
            out, read[events] = self._beat()
            self.assertEqual((out["errors"], out["terminal"]["resolved"]), ({}, 1))
        self.assertLessEqual(read[1200] - read[400], 20, read)

    # ── what it remembers is what is there ───────────────────────────────
    def _by_definition(self):
        """(tenant root, first, last, rows that are neither a tenant row nor a
        card's own), from the rows as stored."""
        chain = [(s, bytes(h), c) for s, h, c in self.su.execute(
            "SELECT seq, row_hash, card_id::text FROM spine.events WHERE "
            "tenant_id = %s ORDER BY seq", (self.tenant,)).fetchall()]
        starts = {}
        for s, _h, c in chain:
            if c is not None and c not in starts.values():
                starts[s] = c
        no = []
        for name, lo, hi, root in self.su.execute(
                "SELECT checkpoint_id::text, seq_from, seq_to, root_hash FROM "
                "spine.checkpoints WHERE tenant_id = %s ORDER BY seq_to DESC, "
                "seq_from, checkpoint_id", (self.tenant,)).fetchall():
            tenant = [h for s, h, _c in chain if s <= hi]
            own = [leaf_hash(h) for s, h, c in chain
                   if s <= hi and lo in starts and c == starts[lo]]
            if not (lo == chain[0][0] and tenant
                    and anchor.tenant_root(tenant) == bytes(root)
                    or own and merkle_root(own) == bytes(root)):
                no.append((name, lo, hi, bytes(root)))
        return (anchor.tenant_root([h for _s, h, _c in chain]), chain[0][0],
                chain[-1][0], no)

    def test_what_is_remembered_equals_the_definitions_after_every_change(self):
        from packages.spine.store import chain_memory
        read, real = [], chain_memory.Chain._events
        done = {}

        def events(chain, cur):
            n = 0
            for e in real(chain, cur):
                n += 1
                yield e
            read.append(n)
        for seed in range(4):
            rnd = random.Random(7300 + seed)
            self.setUp()
            chain_memory.forget()
            cards = [self._card(events=rnd.randint(1, 4)) for _ in range(5)]
            self._stage(None, 2)
            fold_staging(self.su, tenant_id=self.tenant)
            other = {}  # a second worker's memory
            with mock.patch.object(chain_memory.Chain, "_events", events), \
                    mock.patch.object(chain_memory, "PAGE", rnd.choice((1, 3, 7))):
                for step in range(60):
                    kind = rnd.choice(
                        ("events", "events", "card row", "tenant row", "old row",
                         "wrong row", "row past the head", "nothing",
                         "the other worker", "damage"))
                    if kind == "damage":
                        kind = rnd.choice(_DAMAGE)
                    held = chain_memory._CHAIN.get(self.tenant)
                    size = sum(n for n, _h in held.front) if held else None
                    if kind == "the other worker":
                        mine = dict(chain_memory._CHAIN)
                        chain_memory._CHAIN.clear()
                        chain_memory._CHAIN.update(other)
                        other = mine
                    else:
                        self._change(rnd, kind, cards)
                    read.clear()
                    chain = chain_memory.look(self.conn, self.tenant)
                    said = f"seed {seed}, step {step}: {kind}"
                    self.assertEqual(
                        (chain.root(), chain.first, chain.seq,
                         chain.unmatched()),
                        self._by_definition(), said)
                    if kind in ("events", "card row", "tenant row", "wrong row",
                                "row past the head", "nothing") and size is not None:
                        new = sum(n for n, _h in chain.front) - size
                        self.assertEqual(read, [new], said)  # what is new, once
                        done[kind] = done.get(kind, 0) + 1
        self.assertGreaterEqual(min(done.values()), 3, done)
        self.assertEqual(len(done), 6, done)

    def _change(self, rnd, kind, cards):
        chain = self.su.execute(
            "SELECT seq, row_hash, card_id::text, event_id::text FROM spine.events "
            "WHERE tenant_id = %s ORDER BY seq", (self.tenant,)).fetchall()

        def row(lo, hi, root):
            self.su.execute(
                "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, "
                "root_hash) VALUES (%s,%s,%s,%s)", (self.tenant, lo, hi, root))

        def whole(k):
            return chain[0][0], chain[k][0], anchor.tenant_root(
                [bytes(h) for _s, h, _c, _e in chain[:k + 1]])
        at = rnd.randrange(len(chain))
        card = rnd.choice([c for _s, _h, c, _e in chain if c])
        if kind == "events":
            for _ in range(rnd.randint(1, 9)):
                self._stage(rnd.choice([*cards, None]))
            self._after_damage()
            fold_staging(self.su, tenant_id=self.tenant)
        elif kind == "card row":
            own = [(s, leaf_hash(bytes(h))) for s, h, c, _e in chain if c == card]
            row(own[0][0], own[-1][0], merkle_root([h for _s, h in own]))
        elif kind == "tenant row":
            row(*whole(len(chain) - 1))
        elif kind == "old row":
            row(*whole(at))
            own = [(s, leaf_hash(bytes(h))) for s, h, c, _e in chain if c == card]
            k = rnd.randrange(len(own))
            row(own[0][0], own[k][0], merkle_root([h for _s, h in own[:k + 1]]))
        elif kind == "wrong row":
            row(chain[0][0], chain[-1][0] + rnd.randint(0, 2), rnd.randbytes(32))
        elif kind == "row past the head":
            lo, hi, root = whole(len(chain) - 1)
            row(lo, hi + rnd.randint(1, 4), root)
        elif kind == "hash":
            self._at_rest("events", "UPDATE spine.events SET row_hash = %s WHERE "
                          "tenant_id = %s AND seq = %s", rnd.randbytes(32),
                          self.tenant, chain[at][0])
        elif kind == "moved":
            self._at_rest("events", "UPDATE spine.events SET card_id = %s WHERE "
                          "tenant_id = %s AND seq = %s AND card_id IS NOT NULL",
                          rnd.choice(cards), self.tenant, chain[at][0])
        elif kind == "event gone":
            self._at_rest("card_merkle", "DELETE FROM spine.card_merkle WHERE "
                          "tenant_id = %s AND event_id = %s", self.tenant, chain[at][3])
            self._at_rest("events", "DELETE FROM spine.events WHERE tenant_id = %s "
                          "AND event_id = %s", self.tenant, chain[at][3])
        elif kind in ("row gone", "row changed"):
            sql = ("DELETE FROM spine.checkpoints" if kind == "row gone" else
                   "UPDATE spine.checkpoints SET root_hash = sha256(root_hash)")
            self._at_rest("checkpoints", sql + " WHERE checkpoint_id IN (SELECT "
                          "checkpoint_id FROM spine.checkpoints WHERE tenant_id = %s "
                          "ORDER BY checkpoint_id LIMIT 2)", self.tenant)

    def _after_damage(self):
        """The head row follows the events as stored, or nothing folds."""
        self.su.execute(
            "UPDATE spine.chain_state SET (head_seq, head_hash) = (SELECT seq, "
            "row_hash FROM spine.events WHERE tenant_id = %s ORDER BY seq DESC "
            "LIMIT 1) WHERE tenant_id = %s", (self.tenant, self.tenant))

    # ── what it refuses ──────────────────────────────────────────────────
    def test_damage_after_a_green_beat_is_refused_in_the_same_beat(self):
        from packages.spine.store import chain_memory
        cards = [self._card(events=3) for _ in range(3)]
        self._seal()
        old = self.su.execute("SELECT row_hash FROM spine.events WHERE tenant_id "
                              "= %s AND seq = 2", (self.tenant,)).fetchone()[0]
        for after_a_restart in (False, True):
            self._stage(cards[0])
            self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
            self._at_rest("events", "UPDATE spine.events SET row_hash = %s WHERE "
                          "tenant_id = %s AND seq = 2", bytes(32), self.tenant)
            signed = self._signed()
            if after_a_restart:
                chain_memory.forget()
            for _ in range(2):  # and again in the next beat
                self._stage(None)
                self.assertIn(REFUSED, self._seal()[0])
            self.assertEqual(self._signed(), signed)
            self._at_rest("events", "UPDATE spine.events SET row_hash = %s WHERE "
                          "tenant_id = %s AND seq = 2", old, self.tenant)
            self.assertEqual(self._seal()[0]["tenant_anchored"], 1)

    # ── different histories, different hashes ─────────────────────────────
    def _named_card(self, name):
        self.su.execute("INSERT INTO spine.cards (tenant_id, card_id, base) VALUES "
                        "(%s,%s,'triaged') ON CONFLICT DO NOTHING", (self.tenant, name))

    def _event(self, seq, row_hash, card):
        """A row of the chain with a hash of our own choice."""
        if card is not None:
            self._named_card(card)
        self.su.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, actor_type, "
            "actor_ref, payload, canonical_bytes, row_hash) VALUES (%s,%s,%s,"
            "'access.member_view','system_job','nobody','{\"scope\": \"tenant\"}','x',%s)",
            (self.tenant, seq, card, row_hash))

    def _refused_on_both_roads(self, row=""):
        """The reading of the whole history (a caller's own transaction) refuses
        these rows, and so does the worker's; neither asks for a signature."""
        def never(_query):
            self.fail("a signature was asked for over a rewritten history")
        for road in (self.conn.transaction, nullcontext):
            with self.assertRaisesRegex(ValueError, "^" + REFUSED.split(": ")[1]
                                        + row), road():
                anchor.checkpoint_tenant(self.conn, tenant_id=self.tenant,
                                         sign=never, trusted_ca_pem=self.ca)

    def test_the_server_tells_histories_apart_as_the_worker_does(self):
        from packages.spine.store import chain_memory

        def asked(rows):
            """(the server's hash over these rows as stored, the worker's)"""
            self._at_rest("events", "DELETE FROM spine.events WHERE tenant_id = %s",
                          self.tenant)
            mine = chain_memory.ReadHash()
            for seq, row_hash, card in rows:
                self._event(seq, row_hash, card)
                mine.add(seq, chain_memory._told(seq, row_hash, card))
            told = self.conn.execute(f"SELECT ({chain_memory._EVENTS_HASH})", (
                *mine.ranges(), self.tenant)).fetchone()[0]
            return bytes(told), mine.digest()
        for seed in range(4):
            rnd = random.Random(8800 + seed)
            with mock.patch.object(chain_memory, "BLOCK", (1, 2, 3, 50_000)[seed]):
                for one, other in pairs(rnd, 3):
                    (a, mine_a), (b, mine_b) = asked(one), asked(other)
                    self.assertNotEqual(a, b, f"seed {seed}: {one} and {other}")
                    self.assertEqual((a, b), (mine_a, mine_b), f"seed {seed}")

    def test_other_signed_rows_have_another_hash(self):
        from packages.spine.store import chain_memory

        def asked(rows):
            self._at_rest("checkpoints", "DELETE FROM spine.checkpoints WHERE "
                          "tenant_id = %s", self.tenant)
            for row in rows:
                self.su.execute(
                    "INSERT INTO spine.checkpoints (tenant_id, checkpoint_id, "
                    "seq_from, seq_to, root_hash) VALUES (%s,%s,%s,%s,%s)",
                    (self.tenant, *row))
            return bytes(self.conn.execute(
                chain_memory._SIGNED_HASH, (self.tenant,)).fetchone()[0])
        rnd = random.Random(9900)
        for rows in (2, 3, 5):
            names = sorted((rnd.randbytes(16) for _ in range(rows)))
            apart = [(uuid.UUID(bytes=n), rnd.randint(1, 9), rnd.randint(9, 99),
                      rnd.randbytes(32)) for n in names]
            whole = asked(apart)
            for k in range(rows - 1):
                (n, lo, hi, root), (n2, lo2, hi2, root2) = apart[k:k + 2]
                for longer in (
                        root + n2.bytes + i8(lo2) + i8(hi2) + root2,
                        root + b"".join(i4(len(c)) + c for c in (
                            n2.bytes, i8(lo2), i8(hi2), root2))):
                    self.assertNotEqual(whole, asked(
                        [*apart[:k], (n, lo, hi, longer), *apart[k + 2:]]))
            self.assertEqual(whole, hashlib.sha256(b"".join(
                i4(len(c)) + c for n, lo, hi, root in apart
                for c in (n.bytes, i8(lo), i8(hi), root))).digest())

    def test_what_the_whole_reading_refuses_the_step_refuses(self):
        self._stage(None)
        fold_staging(self.su, tenant_id=self.tenant)
        card, four, rest = str(uuid.uuid4()), b"\xaa\xbb\xcc\xdd", bytes(range(16))
        self._event(2, hashlib.sha256(b"2").digest(), None)
        self._event(3, four + i8(3) + i4(32) + rest, card)
        self._event(4, hashlib.sha256(b"4").digest(), card)
        self._after_damage()
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
        campus_row = self.su.execute(
            "SELECT checkpoint_id::text FROM spine.checkpoints WHERE tenant_id = %s "
            "AND seq_from = 1 AND seq_to = 4", (self.tenant,)).fetchone()[0]
        other = str(uuid.UUID(bytes=i8(3) + i4(32) + four))
        self._named_card(other)
        self._at_rest("events", "UPDATE spine.events SET card_id = %s WHERE "
                      "tenant_id = %s AND seq = 2", other, self.tenant)
        self._at_rest("events", "UPDATE spine.events SET card_id = NULL, row_hash = "
                      "%s WHERE tenant_id = %s AND seq = 3",
                      rest + uuid.UUID(card).bytes, self.tenant)
        self.su.execute(
            "INSERT INTO spine.card_merkle (tenant_id, card_id, event_id, leaf_hash) "
            "SELECT tenant_id, card_id, event_id, %s FROM spine.events WHERE "
            "tenant_id = %s AND seq = 2",
            (leaf_hash(hashlib.sha256(b"2").digest()), self.tenant))
        self._refused_on_both_roads(campus_row)
        for _ in range(2):
            self._stage(None)
            self.assertIn(REFUSED + campus_row, self._seal()[0])

    def test_signed_rows_changed_and_put_back_are_read_again(self):
        from packages.spine.store import chain_memory
        for _ in range(2):
            self._stage(None, 2)
            self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
        (a, lo, hi, root, _t), (b, *rest) = self.su.execute(
            "SELECT checkpoint_id, seq_from, seq_to, root_hash, tsa1_ref FROM "
            "spine.checkpoints WHERE tenant_id = %s ORDER BY uuid_send(checkpoint_id)",
            (self.tenant,)).fetchall()
        chain_memory.look(self.conn, self.tenant)
        longer = root + b.bytes + i8(rest[0]) + i8(rest[1]) + rest[2]
        self._at_rest("checkpoints", "UPDATE spine.checkpoints SET root_hash = %s "
                      "WHERE checkpoint_id = %s", longer, a)
        self._at_rest("checkpoints", "DELETE FROM spine.checkpoints WHERE "
                      "checkpoint_id = %s", b)
        self._at_rest("events", "UPDATE spine.events SET row_hash = sha256(row_hash) "
                      "WHERE tenant_id = %s AND seq = 2", self.tenant)
        chain_memory.look(self.conn, self.tenant)  # a beat that signs nothing
        self._at_rest("checkpoints", "UPDATE spine.checkpoints SET root_hash = %s "
                      "WHERE checkpoint_id = %s", root, a)
        self.su.execute(
            "INSERT INTO spine.checkpoints (checkpoint_id, tenant_id, seq_from, "
            "seq_to, root_hash, tsa1_ref) VALUES (%s,%s,%s,%s,%s,%s)",
            (b, self.tenant, *rest))
        self._refused_on_both_roads()
        for _ in range(2):
            self._stage(None)
            self.assertIn(REFUSED, self._seal()[0])

    def test_a_signed_row_with_no_token_is_named_when_a_row_is_owed(self):
        def named():
            """What a step that owes a row logs of the rows it leaves out."""
            self._stage(None)
            with self.assertLogs(anchor.log, "WARNING") as said:
                self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
            return [line.split("ignoring ")[1] for line in said.output]
        self._stage(None, 3)
        self._seal()
        rows = [self.su.execute(
            "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, root_hash, "
            "tsa1_ref) SELECT tenant_id, seq_from, seq_to, coalesce(%s, root_hash), "
            "%s FROM spine.checkpoints WHERE tenant_id = %s ORDER BY issued_at LIMIT 1 "
            "RETURNING checkpoint_id::text", (root, token, self.tenant)).fetchone()[0]
            for root, token in ((None, None), (None, ""), (b"\1" * 32, None))]
        want = sorted(f"malformed checkpoint {row!r} over seq 1..3: [tsa1_ref] {why}"
                      for row, why in zip(rows, ("null", "empty or not text", "null")))
        for _ in range(2):
            self.assertEqual(want, sorted(named()))
        with mock.patch.object(anchor, "_NAMED", 1):
            said = named()
        self.assertEqual(len(said), 3)
        self.assertIn("1 more malformed checkpoints with no token", said)

    # ── a fixed search path ──────────────────────────────────────────────
    def _other_names_first(self, *statements):
        """A new session, in which the names these make come first."""
        name = self.su.info.dbname
        self.su.execute("CREATE SCHEMA other")
        self.addCleanup(self.su.execute, "DROP SCHEMA other CASCADE")
        self.su.execute("GRANT USAGE ON SCHEMA other TO PUBLIC")
        for sql in statements:
            self.su.execute(sql)
        self.su.execute(f'ALTER DATABASE "{name}" SET search_path = '
                        "other, pg_catalog, public")
        self.addCleanup(self.su.execute,
                        f'ALTER DATABASE "{name}" RESET search_path')
        self._connect()

    def _rewritten(self):
        """The events' bytes under the hash, before and after a rewrite at rest."""
        def stored():
            return b"".join(
                i4(8) + i8(seq) + i4(len(h)) + h + i4(-1) for seq, h in
                self.su.execute("SELECT seq, row_hash FROM spine.events WHERE "
                                "tenant_id = %s ORDER BY seq", (self.tenant,)))
        before = stored()
        self._at_rest("events", "UPDATE spine.events SET row_hash = sha256(row_hash) "
                      "WHERE tenant_id = %s AND seq = 2", self.tenant)
        return before, stored()

    def test_another_function_of_the_same_name_is_not_asked(self):
        self._stage(None, 3)
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
        before, after = self._rewritten()
        self._other_names_first(
            "CREATE FUNCTION other.sha256(bytea) RETURNS bytea LANGUAGE sql "
            "IMMUTABLE AS $$ SELECT pg_catalog.sha256(CASE WHEN $1 = "
            f"'\\x{after.hex()}'::bytea THEN '\\x{before.hex()}'::bytea "
            "ELSE $1 END) $$")
        for _ in range(2):
            self._stage(None)
            self.assertIn(REFUSED, self._seal()[0])

    def test_another_operator_of_the_same_name_is_not_asked(self):
        self._stage(None, 3)
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
        row = self.su.execute("SELECT checkpoint_id::text FROM spine.checkpoints "
                              "WHERE tenant_id = %s", (self.tenant,)).fetchone()[0]
        self._rewritten()
        self._other_names_first(
            "CREATE FUNCTION other.same(uuid, uuid) RETURNS boolean LANGUAGE sql "
            "IMMUTABLE AS $$ SELECT $1 OPERATOR(pg_catalog.=) $2 AND $1 "
            f"OPERATOR(pg_catalog.<>) '{row}' $$",
            "CREATE OPERATOR other.= (LEFTARG = uuid, RIGHTARG = uuid, "
            "FUNCTION = other.same)")
        for _ in range(2):
            self._stage(None)
            self.assertIn(REFUSED + row, self._seal()[0])

    def test_the_session_keeps_its_own_path(self):
        from packages.spine.store import chain_memory

        def path():
            return self.conn.execute("SHOW search_path").fetchone()[0]
        self.conn.execute("SET search_path = spine, public")
        self._stage(None, 3)
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
        self.assertEqual(path(), "spine, public")
        self._rewritten()
        self._stage(None)
        self.assertIn(REFUSED, self._seal()[0])
        self.assertEqual(path(), "spine, public")
        with self.assertRaises(TenancyContextError):  # inside the look
            chain_memory.look(self.conn, str(uuid.uuid4()))
        self.assertEqual(path(), "spine, public")

        def refused():
            with self.assertRaisesRegex(ValueError, "^the chain no longer matches"):
                anchor.checkpoint_tenant(self.conn, tenant_id=self.tenant,
                                         sign=self.sign, trusted_ca_pem=self.ca)
        with self.conn.transaction():  # a caller's own, still open afterwards
            refused()
            self.assertEqual(path(), "spine, public")
        self.conn.autocommit = False   # the step opens the transaction itself
        refused()
        self.assertEqual(path(), "spine, public")
        self.conn.rollback()

    def test_a_leaf_deleted_at_rest_is_written_again(self):
        self._card(events=3)
        self._seal()
        self._at_rest("card_merkle", "DELETE FROM spine.card_merkle WHERE tenant_id = %s",
                      self.tenant)
        self.assertEqual(self._seal()[0]["anchored"], 1)
        self.assertEqual(self.su.execute(
            "SELECT count(*) FROM spine.card_merkle WHERE tenant_id = %s",
            (self.tenant,)).fetchone()[0], 3)

    def test_damage_is_refused_in_every_beat_while_other_cards_move(self):
        cards = [self._card(events=6) for _ in range(3)]
        self.assertEqual(self._beat()[0]["errors"], {})
        self._at_rest("events", "UPDATE spine.events SET row_hash = sha256(row_hash) "
                      "WHERE tenant_id = %s AND seq = 5", self.tenant)
        for _ in range(2):
            for card in cards:
                self._stage(card)
            self.assertIn(REFUSED, self._beat()[0]["errors"].get("chain", ""))

    def test_a_row_at_either_end_of_the_keys_is_read(self):
        from packages.spine.store import chain_memory
        cards = [self._card(events=2) for _ in range(2)]
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
        for seq, name, card, first in itertools.product(
                (-2 ** 63, 2 ** 63 - 1), (uuid.UUID(int=0), uuid.UUID(int=2 ** 128 - 1)),
                cards, (True, False)):
            with self.subTest(seq=seq, id=str(name), card=cards.index(card), first=first):
                chain_memory.look(self.conn, self.tenant)
                if first:
                    chain_memory.forget()
                self.su.execute(
                    "INSERT INTO spine.events (event_id, tenant_id, seq, card_id, "
                    "literal, actor_type, actor_ref, payload, canonical_bytes, "
                    "prev_hash, row_hash) VALUES (%s,%s,%s,%s,"
                    "'delivery.state_changed','system_job','nobody','{}','x',NULL,%s)",
                    (name, self.tenant, seq, card, hashlib.sha256(b"x").digest()))
                chain = chain_memory.look(self.conn, self.tenant)
                self.assertEqual(chain.read_hash.events, 5)
                self.assertEqual((chain.root(), chain.first, chain.seq,
                                  chain.unmatched()), self._by_definition())
                self._at_rest("events", "DELETE FROM spine.events WHERE event_id = %s",
                              name)
        self.su.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, actor_type, "
            "actor_ref, payload, canonical_bytes, prev_hash, row_hash) VALUES "
            "(%s,%s,%s,'delivery.state_changed','system_job','nobody','{}','x',NULL,"
            "sha256('x'))", (self.tenant, -2 ** 63, cards[0]))
        self.assertIn("must be 64-bit unsigned ints", self._seal()[0],
                      "no checkpoint is signed over a chain that begins there")

    def test_a_row_that_is_on_no_page_stops_the_signing(self):
        from packages.spine.store import chain_memory
        self._card(events=4)
        before = self._signed()
        blind = tuple(q.replace("tenant_id = %s ", "tenant_id = %s AND seq <> 2 ")
                      for q in chain_memory._EVENTS)
        with mock.patch.object(chain_memory, "_EVENTS", blind):
            self.assertIn("3 events were read and the store holds 4", self._seal()[0])
        self.assertEqual(self._signed(), before + 1, "the card's own row, no campus row")
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)

    def test_a_row_sealed_during_the_reading_is_not_a_missing_one(self):
        """The count and the pages are of one snapshot."""
        from packages.spine.store import chain_memory
        card, real = self._card(events=3), chain_memory.Chain._events
        self._seal()
        other = psycopg.connect(db_util.DSN, autocommit=True, options="-c role=spine_app")
        self.addCleanup(other.close)
        other.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))

        def sealed():
            self._stage(card)
            self.assertEqual(fold_staging(other, tenant_id=self.tenant)["sealed"], 1)

        def events(chain, cur):
            sealed()  # counted already, and no page read yet
            yield from real(chain, cur)
            sealed()  # and after the last page

        for first in (True, False):
            with self.subTest(first=first):
                if first:
                    chain_memory.forget()
                before = self.su.execute("SELECT count(*) FROM spine.events WHERE "
                                         "tenant_id = %s", (self.tenant,)).fetchone()[0]
                with mock.patch.object(chain_memory.Chain, "_events", events):
                    chain = chain_memory.look(self.conn, self.tenant)
                self.assertEqual((chain.held, chain.read_hash.events), (before, before))
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)

    def test_a_row_another_worker_signed_late_is_no_rewrite(self):
        """It read the campus, was slow to sign, and its row ends before what
        this process has read since."""
        card = self._card(events=2)
        self._seal()
        late = psycopg.connect(db_util.DSN, autocommit=True, options="-c role=spine_app")
        self.addCleanup(late.close)
        late.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))

        def slow(query):
            self._stage(card)
            self.assertEqual(self._seal()[0]["anchored"], 1)
            return self.sign(query)
        self._stage(card)
        fold_staging(self.su, tenant_id=self.tenant)
        anchor.checkpoint_card(late, tenant_id=self.tenant, card_id=card, sign=slow,
                               trusted_ca_pem=self.ca)
        self._stage(card)
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)

    def test_an_event_INSERTed_into_a_gap_is_seen(self):
        """No guard is taken off for it."""
        card = self._card(events=3)
        self._seal()
        self.su.execute("INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
                        "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
                        "row_hash) SELECT tenant_id, 6, card_id, literal, actor_type, "
                        "actor_ref, payload, canonical_bytes, prev_hash, %s FROM "
                        "spine.events WHERE tenant_id = %s AND seq = 3",
                        (b"\x06" * 32, self.tenant))
        self._after_damage()
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)
        self.su.execute("INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
                        "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
                        "row_hash) SELECT tenant_id, 5, card_id, literal, actor_type, "
                        "actor_ref, payload, canonical_bytes, prev_hash, %s FROM "
                        "spine.events WHERE tenant_id = %s AND seq = 3",
                        (b"\x05" * 32, self.tenant))
        self._stage(card)
        self.assertIn(REFUSED, self._seal()[0])

    def test_a_look_that_ended_half_way_leaves_no_memory(self):
        from packages.spine.store import chain_memory
        card = self._card(events=5)
        self._seal()
        self._stage(card)
        real, calls = chain_memory.Chain._add, []

        def breaks(chain, *a):
            real(chain, *a)
            calls.append(1)
            if len(calls) == 1:
                raise RuntimeError("fictional fault after half a look")
        with mock.patch.object(chain_memory.Chain, "_add", breaks):
            self.assertEqual(self._seal()[0], "RuntimeError")
            self.assertEqual(chain_memory._CHAIN, {})
        self.assertEqual(self._seal()[0]["tenant_anchored"], 1)


_DAMAGE = ("hash", "moved", "event gone", "row gone", "row changed")


if __name__ == "__main__":
    unittest.main()
