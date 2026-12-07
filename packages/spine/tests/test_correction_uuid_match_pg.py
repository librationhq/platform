"""#2352 live PostgreSQL 18 witnesses under `spine_app` + FORCE RLS.

Drives real notices through the living campus (`test_living_loop`), then
exercises both halves of `#2352` under the non-superuser application role
(`spine_app`, `rolsuper = false`, `rolbypassrls = false`):

1. `notify/correction.py::issue_correction` canonicalizes uppercase, 32-hex,
   braced, whitespace-padded, and `uuid.UUID` inputs for both
   `corrects_event_id` and `corrects_notice_id` into canonical lowercase
   hyphenated strings in `spine.event_staging.payload`, and rejects malformed
   inputs with `ValueError` before touching PostgreSQL.
2. `GET /n/{token}` (`api/app.py::_NOTICE_WORDS` / `_notice_words`) withholds
   (`withheld="corrected"`) retracted notices even when `spine.event_staging`
   already holds pre-existing non-canonical uppercase, 32-hex, or braced
   `corrects_notice_id` rows.
3. Malformed, adversarial, non-string, or padded `corrects_notice_id` rows in
   `spine.event_staging` never raise PostgreSQL `22P02`
   (`InvalidTextRepresentation`), emit zero `ERROR` logs, never false-match,
   and never prevent a real non-canonical correction on the same card from
   withholding the retracted notice.

Fictional data only: Meridian Ridge University (synthetic) and its living-loop
residents (`test_living_loop`).
"""
from __future__ import annotations

import json
import os
import unittest
import uuid

import psycopg

from packages.spine.notify.correction import issue_correction
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_notice_page_content as npc

T1 = loop.T1
OKAFOR = loop.OKAFOR


class CorrectionUuidMatchPg(npc._Witness, unittest.TestCase):
    """Live PG18 + `spine_app` + FORCE RLS witnesses for `#2352`."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    def _corrected(self, r, page, words):
        self._withheld(r, page, npc.CORRECTED)
        self.assertNotIn(words, r.text, "retracted words must not render")

    def _as_app(self) -> str:
        """Switch `GET /n/{token}` to the application's own non-superuser role
        (`spine_app`, `rolsuper = false`, `rolbypassrls = false`)."""
        with self.conn.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD "
                        "'corr-uuid-app-login'")
        self.addCleanup(self.conn.execute,
                        "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        dsn = (f"postgresql://spine_app:corr-uuid-app-login@127.0.0.1:"
               f"{db_util.PORT}/postgres")
        with psycopg.connect(dsn, autocommit=True) as app_conn:
            self.assertEqual(
                app_conn.execute(
                    "SELECT current_user, r.rolsuper, r.rolbypassrls FROM "
                    "pg_roles r WHERE r.rolname = current_user").fetchone(),
                ("spine_app", False, False))
        before = os.environ["SPINE_DATABASE_URL"]
        os.environ["SPINE_DATABASE_URL"] = dsn
        self.addCleanup(os.environ.__setitem__, "SPINE_DATABASE_URL", before)
        return dsn

    def test_issue_correction_canonicalizes_inputs_and_withholds_under_spine_app(  # noqa: E501
            self):
        card, notice, said, token, _ = self._sent("corr-2352-canon")
        approved = self._event(card, "notice.approved")
        dsn = self._as_app()

        variants = [
            ("uppercase", approved.upper(), notice.upper()),
            ("hex32_lower", approved.replace("-", ""), notice.replace("-", "")),
            ("braced_hyphenated", f"{{{approved.upper()}}}",
             f"{{{notice.upper()}}}"),
            ("braced_hex32", f"{{{approved.replace('-', '')}}}",
             f"{{{notice.replace('-', '').upper()}}}"),
            ("whitespace_padded", f"  {approved.upper()}  ",
             f"  {notice}  "),
            ("uuid_objects", uuid.UUID(approved), uuid.UUID(notice)),
        ]
        with psycopg.connect(dsn, autocommit=True) as app_conn:
            app_conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for name, raw_ev, raw_notice in variants:
                with self.subTest(variant=name):
                    is_harm = issue_correction(
                        app_conn,
                        tenant_id=T1,
                        card_id=card,
                        corrects_event_id=raw_ev,
                        reason=f"east stair guidance misdirected residents ({name})",
                        actor_ref="dean-rivera",
                        harmed_recipients=[OKAFOR],
                        corrects_notice_id=raw_notice,
                    )
                    self.assertTrue(is_harm)

            for bad in ("not-a-uuid", "", 123, "\u0660" * 32):
                with self.subTest(bad_event=repr(bad)):
                    with self.assertRaises(ValueError):
                        issue_correction(
                            app_conn,
                            tenant_id=T1,
                            card_id=card,
                            corrects_event_id=bad,
                            reason="invalid event id must refuse cleanly",
                            actor_ref="dean-rivera",
                        )
                with self.subTest(bad_notice=repr(bad)):
                    with self.assertRaises(ValueError):
                        issue_correction(
                            app_conn,
                            tenant_id=T1,
                            card_id=card,
                            corrects_event_id=approved,
                            reason="invalid notice id must refuse cleanly",
                            actor_ref="dean-rivera",
                            corrects_notice_id=bad,
                        )

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload->>'corrects_event_id', "
                "       payload->>'corrects_notice_id' "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'correction.issued' "
                "ORDER BY created_at, staging_id",
                (T1, card),
            )
            rows = cur.fetchall()
        self.assertEqual(len(rows), len(variants))
        for ev_stored, nt_stored in rows:
            self.assertEqual(ev_stored, approved)
            self.assertEqual(nt_stored, notice)

        with self.assertNoLogs(npc.APP_LOG, level="ERROR"):
            r, page = self._page(token)
        self._corrected(r, page, said)

    def test_preexisting_non_canonical_staged_rows_withhold_under_spine_app(
            self):
        """HAND-MINTED pre-existing uncanonicalized `event_staging` rows (the
        exact state left behind by pre-fix `issue_correction` calls): uppercase,
        32-hex, and braced `corrects_notice_id` spellings must all withhold the
        retracted notice on `GET /n/{token}` under `spine_app`."""
        shapes = [
            ("uppercase", lambda n: n.upper()),
            ("hex32_lower", lambda n: n.replace("-", "")),
            ("hex32_upper", lambda n: n.replace("-", "").upper()),
            ("braced_hyphenated", lambda n: f"{{{n.upper()}}}"),
            ("braced_hex32", lambda n: f"{{{n.replace('-', '').upper()}}}"),
        ]
        prepared = []
        for name, fmt in shapes:
            card, notice, said, token, _ = self._sent(f"corr-2352-{name}")
            raw_id = fmt(notice)
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, 'correction.issued', %s)",
                    (T1, card, json.dumps({
                        "corrects_event_id": self._event(
                            card, "notice.approved"),
                        "corrects_notice_id": raw_id,
                        "reason": f"pre-existing {name} correction row",
                        "harmed_recipients": [OKAFOR],
                        "_actor": {"type": "human", "ref": "dean-rivera"},
                    })),
                )
            prepared.append((name, said, token))

        self._as_app()
        for name, said, token in prepared:
            with self.subTest(shape=name):
                with self.assertNoLogs(npc.APP_LOG, level="ERROR"):
                    r, page = self._page(token)
                self._corrected(r, page, said)

    def test_malformed_staged_rows_never_raise_22P02_or_false_match_under_spine_app(  # noqa: E501
            self):
        """HAND-MINTED malformed, adversarial, non-string, and padded
        `corrects_notice_id` rows on the notice's own card must never raise
        PostgreSQL `22P02` (`InvalidTextRepresentation`), must never emit an
        error log, must never false-match, and must not block a genuine
        non-canonical correction staged alongside them."""
        card, notice, said, token, _ = self._sent("corr-2352-malformed")
        hex32 = notice.replace("-", "")
        bad_payloads = [
            {"corrects_notice_id": "not-a-uuid"},
            {"corrects_notice_id": f"not-a-uuid-{hex32}"},
            {"corrects_notice_id": f"{hex32}extra"},
            {"corrects_notice_id": f"{{{notice}"},
            {"corrects_notice_id": f"{notice}}}"},
            {"corrects_notice_id": f" {notice} "},
            {"corrects_notice_id": f"{notice}\n"},
            {"corrects_notice_id": "9" * 200000},
            {"corrects_notice_id": ""},
            {"corrects_notice_id": "\u0660" * 32},
            {"corrects_notice_id": [notice]},
            {"corrects_notice_id": {"notice_id": notice}},
            {"corrects_notice_id": None},
        ]
        with self.conn.cursor() as cur:
            for payload in bad_payloads:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, 'correction.issued', %s)",
                    (T1, card, json.dumps(payload)),
                )

        self._as_app()
        with self.assertNoLogs(npc.APP_LOG, level="ERROR"):
            r, page = self._page(token)
        self._shown(r, page, said)

        # Now stage one real uppercase correction alongside all 13 malformed
        # rows on the same card: the malformed rows must not crash the scan.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'correction.issued', %s)",
                (T1, card, json.dumps({
                    "corrects_event_id": self._event(card, "notice.approved"),
                    "corrects_notice_id": notice.upper(),
                    "reason": "retracted alongside malformed rows",
                    "harmed_recipients": [OKAFOR],
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                })),
            )
        with self.assertNoLogs(npc.APP_LOG, level="ERROR"):
            r, page = self._page(token)
        self._corrected(r, page, said)


if __name__ == "__main__":
    unittest.main()
