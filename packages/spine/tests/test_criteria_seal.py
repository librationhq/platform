# G-19 piece 6 · §5.5 STEP 6 — THE SEAL. The last step, and the only
# IRREVERSIBLE one.
#
# `spine.impact_snapshots` is INSERT-only with an ENABLE ALWAYS trigger
# covering UPDATE, DELETE **and** TRUNCATE. Every refusal witnessed here
# exists because the alternative is a wrong record that cannot be
# corrected — the number an operator is asked to ratify, forever.
import json
import pathlib
import sys
import hashlib
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria.people import (  # noqa: E402
    Audience, Recipient, dedupe, seal_assessment)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)
RELEASE = "meridian-ridge-graph/v0"   # seeded, and FK'd from the snapshot


def _opaque(*parts):
    """An opaque, stable stand-in for a membership row id — carrying no
    person and no place, exactly as the real UUID carries neither."""
    return hashlib.blake2b("::".join(parts).encode(), digest_size=8).hexdigest()


def _r(member, entity="space-a", *, declared=False, source="sis.housing",
       as_of=None,
       high_need=False):
    return Recipient(
        member_ref=member, entity_ref=entity,
        entity_path=((entity, "contains", entity),), relation="residence",
        source="member.declaration" if declared else source,
        as_of=as_of if as_of is not None else NOW - timedelta(hours=1),
        declared=declared, high_need=high_need,
        # §5.6: the sealed trace holds THIS, not the person and not the
        # place. **The first version of this fixture built it as
        # `ref::{member}::{entity}` — and the anti-locating witness
        # below CAUGHT IT**, because a reference that spells out the
        # person beside the place IS the map, whatever it is named. Real
        # refs are row UUIDs, so these are opaque and merely distinct.
        membership_ref=_opaque(member, entity))


class SealAssessment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            return str(cur.fetchone()[0])

    def _aud(self, recipients, **kw):
        kw.setdefault("tenant_id", T1)
        kw.setdefault("card_id", self._card())
        kw.setdefault("release_id", RELEASE)
        kw.setdefault("ontology_release", "synthetic-campus-ontology/v0")
        kw.setdefault("freshness_threshold_seconds", 172800)
        return Audience(recipients=recipients, **kw)

    def _seal(self, audience, version="criteria/v1"):
        return seal_assessment(self.conn, audience=audience,
                               criteria_version=version, now=NOW)

    # ── the seal itself ──────────────────────────────────────────────
    def test_THE_SNAPSHOT_AND_ITS_SEAL_LAND_TOGETHER(self):
        aud = dedupe(self._aud((_r("member-1"), _r("member-2"))))
        sid = self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count, criteria_version, "
                        "graph_release_ref, length(memberships_digest) "
                        "FROM spine.impact_snapshots WHERE snapshot_id = %s",
                        (sid,))
            count, version, release, dlen = cur.fetchone()
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'impact.assessed' AND card_id = %s",
                        (aud.card_id,))
            payload = cur.fetchone()[0]
        self.assertEqual((count, version, release, dlen),
                         (2, "criteria/v1", RELEASE, 32))
        self.assertEqual(payload["snapshot_id"], sid)

    def test_RECIPIENT_COUNT_COUNTS_PEOPLE_NOT_REASONS(self):
        """§5.5's magnitude guard parks a delta *">5% of the audience or
        >25 MEMBERS"*, and `0006` gave the column no comment saying
        which. One member reached by a membership AND by their own
        declaration is ONE — the duplicate a door pinned."""
        aud = dedupe(self._aud((
            _r("member-1"), _r("member-1", "asset-x", declared=True),
            _r("member-2"))))
        self.assertEqual(len(aud.recipients), 3)
        sid = self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count FROM spine.impact_snapshots "
                        "WHERE snapshot_id = %s", (sid,))
            self.assertEqual(cur.fetchone()[0], 2,
                             "the sealed count is REASONS — one person is "
                             "counted twice for having two of them, and "
                             "this row is immutable")

    def test_AN_UNDEDUPED_AUDIENCE_IS_REFUSED(self):
        """`people` is `None` until step 5 runs. Sealing then would
        write a count of REASONS into a column that means PEOPLE — into
        a row no UPDATE, DELETE or TRUNCATE can correct."""
        with self.assertRaises(ValueError) as caught:
            self._seal(self._aud((_r("member-1"),)))
        self.assertIn("deduped", str(caught.exception))

    def test_EVERY_WAY_THE_ANSWER_IS_SHORT_RIDES_IN_THE_SEAL(self):
        """**DERIVED OVER THE AUDIENCE, NOT A LIST.** §5.5 makes each of
        these a VISIBLE narrowing; a seal recording only the count makes
        them un-auditable the moment the row is immutable."""
        aud = dedupe(self._aud(
            (_r("member-1"),), truncated_at_depth=True,
            unfollowed=("space-beyond",), unknown_seeds=("space-typo",),
            coverage_gap=(("role", NOW),), stale_sources=("sis.batch",),
            entities_without_people=("hallway",),
            entities_whose_people_were_all_excluded=("space-y",),
            entities_whose_declarations_were_all_revoked=("asset-x",),
            possible_ref_case_mismatch=("Space-A",)))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'impact.assessed' AND card_id = %s",
                        (aud.card_id,))
            payload = cur.fetchone()[0]
        for field, expected in (
                ("truncated_at_depth", True),
                ("unfollowed", ["space-beyond"]),
                ("unknown_seeds", ["space-typo"]),
                ("coverage_gap", ["role"]),
                ("stale_sources", ["sis.batch"]),
                ("entities_without_people", ["hallway"]),
                ("entities_whose_people_were_all_excluded", ["space-y"]),
                ("entities_whose_declarations_were_all_revoked", ["asset-x"]),
                ("possible_ref_case_mismatch", ["Space-A"])):
            with self.subTest(field=field):
                self.assertEqual(payload[field], expected,
                                 f"{field} is not in the seal — §5.5 makes "
                                 "it a visible narrowing and the row is "
                                 "immutable")

    def test_THE_TRACE_CARRIES_EVERY_REASON_AND_THE_CORROBORATION(self):
        """§5.5 step 5: each recipient carries an inclusion-reason
        trace. Sealed, so a person can be told why — or an auditor can
        see that no single reason was clean on both axes."""
        aud = dedupe(self._aud((
            _r("member-1"), _r("member-1", "asset-x", declared=True,
                               high_need=True))))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                        "WHERE card_id = %s", (aud.card_id,))
            traces = cur.fetchone()[0]
        self.assertEqual(len(traces), 1)
        # **REFERENCES, NOT INLINE PERSON-DATA (§5.6).** The trace
        # carries row ids and the shape of the reasoning — never the
        # person↔place pair, which a door rebuilt into the forbidden map
        # from this column with one CREATE VIEW, permanently, because
        # the row is INSERT-only and the D-023.1 shred clock can never
        # reach inline data.
        self.assertEqual(len(traces[0]["reason_refs"]), 2,
                         "the sealed trace kept one reference — the other "
                         "half of why this person was notified is gone")
        self.assertNotIn("member_ref", json.dumps(traces),
                         "the sealed trace names a PERSON inline")
        self.assertNotIn("space-a", json.dumps(traces),
                         "the sealed trace names a PLACE inline — with a "
                         "person beside it that is the map §5.5 forbids")
        self.assertTrue(traces[0]["high_need"])
        self.assertTrue(traces[0]["declared"])
        self.assertIn("corroborated_by_one_reason", traces[0])

    # ── the input boundary, where every door has found the defect ────
    def test_EVERY_MISSING_NOT_NULL_REFUSES_RATHER_THAN_GUESSING(self):
        aud = dedupe(self._aud((_r("member-1"),)))
        from dataclasses import replace
        with self.assertRaises(ValueError):          # no graph release
            self._seal(replace(aud, release_id=""))
        with self.assertRaises(ValueError):          # no card binding
            self._seal(replace(aud, card_id=""))
        for bad in ("has a space", "", "x" * 65):
            with self.subTest(version=bad[:12]), self.assertRaises(ValueError):
                self._seal(aud, version=bad)

    def test_A_ONE_IDENTITY_SWAP_UNDER_CONSTANT_COUNT_BREAKS_THE_DIGEST(self):
        """**§5.6's negative acceptance criterion, verbatim:** *"a
        one-identity swap under constant count and sample must FAIL
        approval verification."* A door swapped one DECLARATION HOLDER
        for another — same count, same everything else — and got a
        byte-identical digest, because `0057` had scoped the digest to
        memberships by reasoning from the column's NAME."""
        a = dedupe(self._aud((_r("m-1"), _r("m-2"),
                              _r("m-3", "asset-x", declared=True))))
        b = dedupe(self._aud((_r("m-1"), _r("m-2"),
                              _r("m-4", "asset-x", declared=True))))
        seen = []
        for aud in (a, b):
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT memberships_digest, recipient_count "
                            "FROM spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                d, n = cur.fetchone()
                seen.append((bytes(d), n))
        self.assertEqual(seen[0][1], seen[1][1], "the counts differ, so "
                                                 "this is not a swap under "
                                                 "CONSTANT count")
        self.assertNotEqual(seen[0][0], seen[1][0],
                            "two different audiences of equal size digest "
                            "identically — the approval binds a summary "
                            "and not the recipient SET")

    def test_THE_DIGEST_IS_THE_SAME_IN_EVERY_SESSION_TIMEZONE(self):
        """**THE FIRST VERSION OF THIS WITNESS COULD NOT SEE ITS OWN
        SABOTAGE.** It set `TimeZone` on the session and digested an
        audience built by `_r()` — whose `as_of` is a Python datetime
        that never went near the database. Restoring the defect
        (`.isoformat()` in place of `.astimezone(UTC).isoformat()`)
        left it GREEN, because a session setting cannot reach a value
        the session never rendered.

        So the `as_of` here is READ BACK OUT OF POSTGRES, which is where
        the defect lives: `as_of` is `timestamptz`, psycopg returns it
        as an aware datetime in the SESSION's zone, and `isoformat()`
        then writes that zone into the digest. Nothing in this repo pins
        `TimeZone` and the snapshot records none — so a verifier on a
        differently-configured session would call a truthful audience
        tampered with."""
        digests = []
        for zone in ("UTC", "America/New_York", "Asia/Kolkata"):
            with self.conn.cursor() as cur:
                # SET takes no bind parameters; `zone` is a literal from the
                # loop above, never input.
                cur.execute(f"SET TimeZone = '{zone}'")
                cur.execute("SELECT %s::timestamptz", (NOW,))
                as_of_from_pg, = cur.fetchone()
            self.assertEqual(as_of_from_pg, NOW,
                             "psycopg returned a different INSTANT, so "
                             "this witness is measuring a data bug and "
                             "not a rendering one")
            aud = dedupe(self._aud((_r("m-tz", as_of=as_of_from_pg),)))
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT memberships_digest FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                digests.append(bytes(cur.fetchone()[0]))
            with self.conn.cursor() as cur:
                cur.execute("RESET TimeZone")
        self.assertEqual(len(set(digests)), 1,
                         "the same instant digested differently per "
                         "session timezone — an unrecorded connection "
                         "setting decides whether a sealed proof verifies")

    def test_THE_DIGEST_COMMITS_TO_THE_MEMBERSHIP_EVIDENCE(self):
        """§5.5's *"memberships-as-of"*. Same evidence → same digest,
        whatever order the rows arrived in; different evidence → a
        different one. **Declared reasons are OUT by decision** (`0057`):
        they are reproducible by `0055`'s immutability instead, and the
        residual — this digest cannot DETECT a declaration change — is
        stated rather than implied."""
        a = dedupe(self._aud((_r("m-1"), _r("m-2"))))
        b = dedupe(self._aud((_r("m-2"), _r("m-1"))))   # same, reordered
        c = dedupe(self._aud((_r("m-1"), _r("m-3"))))   # different
        d = dedupe(self._aud((_r("m-1"), _r("m-2"),
                              _r("m-9", "asset-x", declared=True))))
        digests = {}
        for name, aud in (("a", a), ("b", b), ("c", c), ("d", d)):
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT memberships_digest FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                digests[name] = bytes(cur.fetchone()[0])
        self.assertEqual(digests["a"], digests["b"],
                         "row ORDER changed the digest — the same evidence "
                         "must commit to the same value")
        self.assertNotEqual(digests["a"], digests["c"],
                            "different membership evidence digests the "
                            "same, so the commitment proves nothing")
        self.assertNotEqual(
            digests["a"], digests["d"],
            "a DECLARED reason did NOT move the digest — §5.6's negative "
            "AC is that a one-identity swap under constant count must "
            "FAIL verification, and excluding declarations made it "
            "succeed for the high_need class")

    def test_THE_SEALED_ROW_CANNOT_BE_CORRECTED(self):
        """The reason every refusal above exists."""
        aud = dedupe(self._aud((_r("member-1"),)))
        sid = self._seal(aud)
        for sql in ("UPDATE spine.impact_snapshots SET recipient_count = 99 "
                    "WHERE snapshot_id = %s",
                    "DELETE FROM spine.impact_snapshots WHERE snapshot_id = %s"):
            with self.subTest(sql=sql.split()[0]):
                with self.conn.cursor() as cur:
                    with self.assertRaises(psycopg.errors.RaiseException):
                        cur.execute(sql, (sid,))


if __name__ == "__main__":
    unittest.main()
