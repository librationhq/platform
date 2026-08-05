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


def _r(member, entity="space-a", *, declared=False, source="sis.housing",
       high_need=False):
    return Recipient(
        member_ref=member, entity_ref=entity,
        entity_path=((entity, "contains", entity),), relation="residence",
        source="member.declaration" if declared else source,
        as_of=NOW - timedelta(hours=1), declared=declared,
        high_need=high_need)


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
        self.assertEqual(len(traces[0]["reasons"]), 2,
                         "the sealed trace kept one reason — the other "
                         "half of why this person was notified is gone")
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
        self.assertEqual(digests["a"], digests["d"],
                         "a DECLARED reason moved the memberships digest "
                         "— 0057 says this column commits to membership "
                         "evidence only")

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
