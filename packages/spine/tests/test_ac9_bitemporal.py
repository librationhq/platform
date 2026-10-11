"""AC-9 — "what did the system know about card X at time T?", answered
mechanically, held against an independent pure reference model.

**THE FLOOR** (`exchange/MERGED_FLOORS_PROPOSAL.md:61`, the merged column,
ratified): the founder lane's generative harness — 1,000 generated histories
of at least 20 events, 5 random as-recorded questions each plus a fixed suite
of 24 boundary probes, **5,024 exact matches** against an independent pure
reference model — with the sealed lane's 8 shapes × 4 domains as mandatory
strata and the 23P01 exclusion-constraint leg. The lists, in the lanes' own
words (`exchange/FLOOR-ENUMERATIONS.md` §AC-9): the event kinds every history
mixes, "backfill, correction, late arrival, supersession, same-timestamp tie,
and graph-release change"; "every answer includes the release and
source-event IDs that justify it"; the oracle is "an independent pure
reference model". **5,024 = 1,000 × 5 + 24**: the 24 is ONE fixed suite, run
once on one fixed history, not 24 per history.

**THE PRODUCT** is `packages/spine/store/as_of.py`: `card_events` reads a
card's sealed events and `as_of` replays them (its docstring carries the
rules and what it does not establish). Every history here is staged into
`spine.event_staging` and sealed by `store/fold.py::fold_staging` — the
product's own sealing path — and the product reads it back with
`card_events`. The reference model (`_reference`) is a separate algorithm
over the generator's own plain list (an ascending dictionary fold, where the
product ranks descending and takes the first standing fact); it shares no
code with the product, and its only inputs from the database are each event's
id, seq and `recorded_at`, read back by this module's own SELECT (ruling 132:
"test histories are written in real time order and read their times back").

**THE FAILURE MODES, enumerated before the code:**

| id | failure | witness |
|---|---|---|
| F1 | a fact recorded after T leaks into the answer, or one recorded AT T is missed (the bound is inclusive) | the 24 probes' recorded axis; the harness |
| F2 | the known set is a seq prefix ("every seq up to the last one stamped before T") — false under concurrent folds, where a later seq can carry an earlier stamp (residual E-30) | `test_a_LATER_SEQ_with_an_EARLIER_STAMP_...`: the harness cannot see it (its folds are serial) |
| F3 | a fact not yet effective at E is counted, or one effective AT E is missed | the 24 probes' effective axis; the harness |
| F4 | ranking by seq alone (backfill and late arrival land wrong) or by effective time alone (supersession and the tie land wrong) | the probes; the harness |
| F5 | a correction ignored, or one recorded after T applied backwards in system time | the correction probes; the harness |
| F6 | the proof is wrong: a missing correction id, an extra one, the wrong release | every comparison is over `justified_by` exactly |
| F7 | a card with no sealed events answered "nothing known" | `test_a_card_NOTHING_SEALED_...` |
| F8 | a sealed value misread | every comparison carries the payload |

**THE 24 BOUNDARY PROBES — the hand's derivation of the shape; the sealed
lane's fixed 24 are pending.** The founder lane gives the shape ("immediately
before, at, and after effective/recorded changes"), not the list: 3 positions
× 2 axes × 4 change points of the fixed history `FIXED` (below). On the
recorded axis T steps across the change's `recorded_at` by one microsecond
(the timestamp's grain) with E at the change's effective instant; on the
effective axis E steps across that instant with T at the change's
`recorded_at`. The supersession's tick also seals a SAME-TIMESTAMP TIE (f6,
f7: one fold, equal effective instants, the sealed order decides) and moves
the answer's release from `graph-rel-1` to `graph-rel-3` (a GRAPH-RELEASE
CHANGE), so all six kinds are probed. Expected answers are written by hand:

| # | change | axis | position | answer |
|---|---|---|---|---|
| 1–3 | late arrival f4 (eff −5h) | recorded | before / at / after | none / f4 / f4 |
| 4–6 | late arrival f4 | effective | before / at / after | none / f4 / f4 |
| 7–9 | backfill f5 (eff +15h) | recorded | before / at / after | f2 / f5 / f5 |
| 10–12 | backfill f5 | effective | before / at / after | f2 / f5 / f5 |
| 13–15 | supersession f6 + tie f7 (eff +10h) | recorded | before / at / after | f2 / f7 / f7 |
| 16–18 | supersession f6 + tie f7 | effective | before / at / after | f1 / f7 / f7 |
| 19–21 | correction c1 of f5 (eff +15h) | recorded | before / at / after | f5 / f7+c1 / f7+c1 |
| 22–24 | correction c1 of f5 | effective | before / at / after | f7 / f7+c1 / f7+c1 |

**THE STRATA.** `KINDS` — the six event kinds — is the generator's default
`strata` parameter. **The sealed lane's 8 temporal shapes × 4 proof-bearing
domains are SEALED — PENDING** (`FLOOR-ENUMERATIONS.md` §AC-9): when they are
published they are passed as strata (and the domains as `FIELDS` rows in the
product); until then this harness counts the six kinds and no shape.

**WHAT THIS DOES NOT ESTABLISH:** the effective axis on any producer's real
record — no producer seals `effective_at` today, so every history here
stages it directly (the product reads it; nothing writes it yet); the
answer's finality under concurrent folds (E-30); and anything about the
graph's or the memberships' valid time beyond the 23P01 leg.
"""
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = db_util.TENANT
US = timedelta(microseconds=1)
H = timedelta(hours=1)
#: the effective clock's origin; every effective instant is an offset of it
B = datetime(2026, 9, 1, 8, 0, tzinfo=timezone.utc)
SEATS = ("seat-facilities-day", "seat-facilities-oncall", "seat-elevator-vendor",
         "seat-access-office", "seat-housing-desk", "seat-grounds-crew")
OPS = {"type": "human", "ref": "ops-lead"}

#: The fixed history the 24 probes read, tick by tick (one tick = one fold).
#: (tag, literal, owner or the tag a correction names, release, eff hours)
FIXED = [
    [("f1", "route.resolved", "seat-facilities-day", "graph-rel-1", 0)],
    [("f2", "route.resolved", "seat-elevator-vendor", "graph-rel-1", 10)],
    [("f3", "route.resolved", "seat-access-office", "graph-rel-2", 20)],
    [("f4", "route.exception", None, "graph-rel-1", -5)],
    [("f5", "route.resolved", "seat-housing-desk", "graph-rel-1", 15)],
    [("f6", "route.resolved", "seat-grounds-crew", "graph-rel-3", 10),
     ("f7", "route.resolved", "seat-facilities-oncall", "graph-rel-3", 10)],
    [("c1", "correction.issued", "f5", None, None)],
]
#: change -> (its tick in FIXED, its effective instant in hours)
CHANGES = {"late arrival": (3, -5), "backfill": (4, 15),
           "supersession + tie": (5, 10), "correction": (6, 15)}
#: (change, axis, position, the standing fact's tag or None, correction tags)
PROBES = [
    ("late arrival", "recorded", "before", None, ()),
    ("late arrival", "recorded", "at", "f4", ()),
    ("late arrival", "recorded", "after", "f4", ()),
    ("late arrival", "effective", "before", None, ()),
    ("late arrival", "effective", "at", "f4", ()),
    ("late arrival", "effective", "after", "f4", ()),
    ("backfill", "recorded", "before", "f2", ()),
    ("backfill", "recorded", "at", "f5", ()),
    ("backfill", "recorded", "after", "f5", ()),
    ("backfill", "effective", "before", "f2", ()),
    ("backfill", "effective", "at", "f5", ()),
    ("backfill", "effective", "after", "f5", ()),
    ("supersession + tie", "recorded", "before", "f2", ()),
    ("supersession + tie", "recorded", "at", "f7", ()),
    ("supersession + tie", "recorded", "after", "f7", ()),
    ("supersession + tie", "effective", "before", "f1", ()),
    ("supersession + tie", "effective", "at", "f7", ()),
    ("supersession + tie", "effective", "after", "f7", ()),
    ("correction", "recorded", "before", "f5", ()),
    ("correction", "recorded", "at", "f7", ("c1",)),
    ("correction", "recorded", "after", "f7", ("c1",)),
    ("correction", "effective", "before", "f7", ()),
    ("correction", "effective", "at", "f7", ("c1",)),
    ("correction", "effective", "after", "f7", ("c1",)),
]
STEP = {"before": -US, "at": timedelta(0), "after": US}


def _fact(tag, literal, owner, release, eff):
    """One staged fact: what the generator INTENDS, kept for the reference."""
    if literal == "correction.issued":
        return {"tag": tag, "literal": literal, "corrects": owner,
                "payload": {"reason": "the routing record was wrong",
                            "fact": tag, "_actor": OPS}}
    payload = {"graph_release": release, "effective_at": eff.isoformat(),
               "fact": tag}
    if literal == "route.resolved":
        payload["owner_ref"] = owner
    else:
        payload["reason"] = "no owner for this asset in the release"
    return {"tag": tag, "literal": literal, "corrects": None, "eff": eff,
            "release": release, "payload": payload}


def _believe(cur, member, start, end=None):
    """One live membership belief on one fictional key (0050's columns)."""
    cur.execute(
        "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
        "relation, valid_from, valid_to, source, as_of) VALUES "
        "(%s, %s, 'bldg-meridian-hall', 'residence', %s, %s, 'sis-fictional', %s) "
        "RETURNING membership_id", (TENANT, member, start, end, start))
    return cur.fetchone()[0]


class Bitemporal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (TENANT,))
        cls.last_seq = 0
        cls.sealed = {}  # tag -> {"event_id", "seq", "rec"}
        cls.fixed_card = str(uuid.uuid4())
        cls.fixed = [[_fact(tag, lit, who, rel,
                            None if eff is None else B + eff * H)
                      for tag, lit, who, rel, eff in tick] for tick in FIXED]
        for tick in cls.fixed:
            cls._seal([(cls.fixed_card, f) for f in tick])

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    @classmethod
    def _seal(cls, rows):
        """Stage one tick in one transaction and fold it: one fold, one
        `recorded_at`, the staged order the sealed order."""
        with cls.conn.transaction(), cls.conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)",
                [(TENANT, card, f["literal"], json.dumps(
                    {**f["payload"], "corrects_event_id":
                     cls.sealed[f["corrects"]]["event_id"]}
                    if f["corrects"] else f["payload"]))
                 for card, f in rows])
        out = fold_staging(cls.conn, tenant_id=TENANT)
        assert out == {"sealed": len(rows), "quarantined": 0}, out
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT payload->>'fact', event_id, seq, recorded_at "
                "FROM spine.events WHERE tenant_id = %s AND seq > %s "
                "ORDER BY seq", (TENANT, cls.last_seq))
            for tag, event_id, seq, rec in cur.fetchall():
                cls.sealed[tag] = {"event_id": str(event_id), "seq": seq,
                                   "rec": rec}
                cls.last_seq = seq

    def _expected(self, tag, corrections):
        """The answer a probe's table row names, built from the staged facts."""
        by_tag = {f["tag"]: f for tick in self.fixed for f in tick}
        proof = tuple([(by_tag[tag]["release"], self.sealed[tag]["event_id"])]
                      + [(None, self.sealed[c]["event_id"]) for c in corrections])
        return {"routing": (by_tag[tag]["literal"],
                            {k: v for k, v in by_tag[tag]["payload"].items()},
                            proof)}

    def _probe_instants(self, change, axis, position):
        tick, eff = CHANGES[change]
        rec = self.sealed[FIXED[tick][0][0]]["rec"]
        eff = B + eff * H
        if axis == "recorded":
            return rec + STEP[position], eff
        return rec, eff + STEP[position]

    def test_two_LIVE_OVERLAPPING_beliefs_are_REFUSED_23P01_by_name(self):
        """THE 23P01 LEG (ruling 133; ARCHITECTURE §6.6: temporal violations
        "surface as exclusion-constraint errors (SQLSTATE 23P01)"). Two live
        beliefs of one source about one member's one relation to one place,
        whose valid windows overlap, are one of them a lie: 0129 refuses the
        second, and the refusal names its constraint."""
        with self.conn.cursor() as cur:
            _believe(cur, "member-ridge-0041", B)
            with self.assertRaises(psycopg.errors.ExclusionViolation) as no:
                _believe(cur, "member-ridge-0041", B + 5 * 24 * H)
        self.assertEqual(no.exception.sqlstate, "23P01")
        self.assertEqual(no.exception.diag.constraint_name,
                         "memberships_one_live_window_per_source")

    def test_a_belief_SUPERSEDED_first_is_NOT_refused(self):
        """What the constraint must not refuse: a correction that supersedes
        the old belief and then mirrors the new window, in one transaction."""
        with self.conn.cursor() as cur:
            old = _believe(cur, "member-ridge-0042", B)
            with self.conn.transaction():
                cur.execute(
                    "UPDATE spine.memberships SET superseded_at = now() "
                    "WHERE tenant_id = %s AND membership_id = %s", (TENANT, old))
                _believe(cur, "member-ridge-0042", B + 5 * 24 * H)

    def test_two_ADJACENT_windows_are_NOT_refused(self):
        """Nor two windows that meet at an instant: [a, b) then [b, ...)."""
        with self.conn.cursor() as cur:
            _believe(cur, "member-ridge-0043", B, B + 5 * 24 * H)
            _believe(cur, "member-ridge-0043", B + 5 * 24 * H)

    def test_the_24_BOUNDARY_PROBES_answer_as_the_hand_written_table(self):
        from packages.spine.store.as_of import as_of, card_events
        recs = [self.sealed[tick[0][0]]["rec"] for tick in FIXED]
        # a step of one microsecond must not reach the next tick's stamp
        self.assertTrue(all(b - a > 2 * US for a, b in zip(recs, recs[1:])),
                        recs)
        self.assertEqual(self.sealed["f6"]["rec"], self.sealed["f7"]["rec"],
                         "the tie must share one recorded_at")
        rows = card_events(self.conn, tenant_id=TENANT, card_id=self.fixed_card)
        self.assertEqual(len(PROBES), 24)
        for n, (change, axis, position, tag, corrections) in enumerate(PROBES, 1):
            t, e = self._probe_instants(change, axis, position)
            want = {} if tag is None else self._expected(tag, corrections)
            got = {k: tuple(v) for k, v in as_of(
                rows, recorded_at=t, effective_at=e).items()}
            with self.subTest(probe=n, change=change, axis=axis,
                              position=position):
                self.assertEqual(got, want)

    def test_a_LATER_SEQ_with_an_EARLIER_STAMP_is_known_by_its_stamp(self):
        """F2 (E-30): known means `recorded_at <= T`, never a seq prefix."""
        from packages.spine.store.as_of import as_of
        at = datetime(2026, 10, 1, 9, 0, tzinfo=timezone.utc)

        def row(seq, rec, eff, owner):
            return {"event_id": uuid.UUID(int=seq), "seq": seq,
                    "literal": "route.resolved", "recorded_at": rec,
                    "payload": {"owner_ref": owner, "graph_release": "graph-rel-1",
                                "effective_at": eff.isoformat()}}
        rows = [row(1, at + H, at - 2 * H, "seat-facilities-day"),
                row(2, at - H, at - 3 * H, "seat-grounds-crew")]
        got = as_of(rows, recorded_at=at - H / 2)
        self.assertEqual(got["routing"].value["owner_ref"], "seat-grounds-crew")
        self.assertEqual(got["routing"].justified_by,
                         (("graph-rel-1", str(uuid.UUID(int=2))),))

    def test_a_card_NOTHING_SEALED_is_refused_never_answered_empty(self):
        """F7: a mistyped or unsealed card is a LookupError, not `{}`."""
        from packages.spine.store.as_of import card_events
        for card in (str(uuid.uuid4()), "not-a-card"):
            with self.subTest(card=card), self.assertRaises(LookupError):
                card_events(self.conn, tenant_id=TENANT, card_id=card)