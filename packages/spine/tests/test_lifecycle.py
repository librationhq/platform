"""D6 — THE ACTS THAT LET A NOTICE END (Q-30, ruled: build order D6 first).

Until this slice, nothing in the system could end a notice. Every writer
of `spine.notices.state` stopped at `notice_active`: ops clears a water
outage in four hours and the institution's own page says "in effect" for
six more days, because `run_send`'s 7-day seed clock was the only ending.
The four endings have been ratified everywhere EXCEPT in an act: 0003's
CHECK carries the states, 0002 carries the literals (`notice.resolved`,
`notice.expired`, `notice.withdrawn`, `notice.rejected`), the statespec
carries the edges, and the notice page renders all four honestly — to
rows no production path could reach. D6 is the writer all of that has
been waiting for.

THE RATIFIED EDGES, from `statespec/model.py`, not invented:
  * resolve: notice_active → notice_resolved — "the honest lifecycle
    end; its audience is SERVED";
  * expire: notice_active → expired — same law;
  * withdraw: draft/pending_approval → withdrawn — "§5.9 (B-4): drafter
    abandons pre-approval — a DRAFT-side terminal; terminates the draft,
    NEVER the audience obligation";
  * reject: pending_approval → rejected — "approver declines".

THE COVENANT'S SHAPE, from `record_approval`'s own pattern: a named human
(non-blank), a non-empty reason, the state move and its seal in ONE
transaction.

THE HELD-ROW HALF IS THE SAME ACT: a resolved notice's still-queued rows
are WITHDRAWN-NOT-SENT — moved to `endpoint_suppressed` with the reason
on the row (the `declaration_revoked` precedent already made that state
the record's never-sent-with-a-reason terminal; a NEW state would be
unratified vocabulary). `verify_hold_epoch`'s state leg and
`release_deferred`'s scan then have nothing to skip: the rows are ENDED,
not stranded.
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    expire_notice, reject_notice, resolve_notice, withdraw_notice)
from packages.spine.notify.send import release_deferred  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "lifecycle-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class Adapter:
    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class Lifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (D6)',"
                "'2026-08-07','the lifecycle campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"d6"}'))
            for sfx in ("res", "exp", "wd", "rej", "held", "page", "guard"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, f"space-d6-{sfx}",
                     f"Lifecycle Hall {sfx}",
                     '{"source_document": "plan.pdf"}'))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _drafted(self, sfx, phone="+15550190"):
        space = f"space-d6-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"d6-{sfx}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s) ON CONFLICT DO NOTHING",
                (T1, ref, space, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "SELECT %s,%s,'sms',%s,'sis.contacts',%s,%s WHERE NOT "
                "EXISTS (SELECT 1 FROM spine.member_contacts WHERE "
                "member_ref = %s AND superseded_at IS NULL)",
                (T1, ref, phone, NOW - timedelta(hours=1), NOW, ref))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        return drafted["notice_id"], card, ref

    def _active(self, sfx, phone="+15550190", held_until=None):
        """A notice_active notice, optionally with one still-held row."""
        notice, card, ref = self._drafted(sfx, phone)
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera",
                        reason="the outage affects Lifecycle Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE notice_id = %s", (notice,))
            if held_until is not None:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "deferred_until, detail) VALUES (%s,%s,%s,'sms',%s,"
                    "'queued',%s,'held for quiet hours')",
                    (T1, notice, ref, phone, held_until))
            cur.execute("UPDATE spine.notices SET state = 'notice_active' "
                        "WHERE notice_id = %s", (notice,))
        return notice, card, ref

    def _seal_of(self, card, literal):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = %s", (card, literal))
            return cur.fetchall()

    def test_RESOLVE_moves_seals_and_ENDS_the_held_rows_in_one_act(self):
        """The whole point of D6 in one witness: ops clears the outage,
        a named human resolves with a reason, the state moves, the seal
        lands, and the still-held row is ENDED — never sent, never
        stranded, its reason on the row."""
        notice, card, ref = self._active(
            "held", held_until=datetime.now(timezone.utc) + timedelta(hours=6))
        out = resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                             actor_ref="ops-lead",
                             reason="water restored to Lifecycle Hall")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "notice_resolved")
            cur.execute("SELECT state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            state, detail = cur.fetchone()
        self.assertEqual(state, "endpoint_suppressed",
                         "the held row was left queued — stranded behind "
                         "a resolved notice")
        self.assertIn("resolved", (detail or "").lower(),
                      "the ended row does not say why it was never sent")
        seals = self._seal_of(card, "notice.resolved")
        self.assertEqual(len(seals), 1, "the act did not seal")
        payload = seals[0][0]
        self.assertEqual(payload["actor_ref"], "ops-lead")
        self.assertIn("water restored", payload["reason"])
        self.assertEqual(payload["held_rows_withdrawn"], 1,
                         "the seal does not carry the withheld count")
        self.assertEqual(out["held_rows_withdrawn"], 1)
        # and the sweeper has NOTHING to skip: the rows are ended.
        adapter = Adapter()
        swept = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertNotIn("+15550190", adapter.sent,
                         "a resolved notice's row was driven to the wire")

    def test_the_PAGE_finally_meets_a_REAL_resolved_notice(self):
        """The page's over-state messages were built and witnessed against
        hand-driven rows; this is the first PRODUCTION-SHAPED producer
        reaching them."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        client = TestClient(app)
        notice, card, ref = self._active(
            "page", phone="+15550191",
            held_until=datetime.now(timezone.utc) + timedelta(hours=6))
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE notice_id = %s", (notice,))
            token = cur.fetchone()[0]
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="incident closed")
        r = client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200)
        self.assertIn("has been resolved", r.text,
                      "the page does not tell the reader the notice is "
                      "over — the overclaim D6 exists to end")
        self.assertNotIn("is valid until", r.text)

    def test_the_seal_SURVIVES_THE_FOLD_into_the_chain_itself(self):
        """**THE DOOR'S P0, AS A WITNESS.** The first version sealed with
        actor_type "named_human" — a word 0002's CHECK does not ratify —
        so every ending's event would have raised at fold, been
        quarantined, marked folded, and NEVER retried: the one act that
        most needs to be provably a named human's, permanently absent
        from the chain, silently. Every prior witness read
        `event_staging` — one table short of the truth. This one runs the
        fold and reads `spine.events.actor_type` off the chain."""
        from packages.spine.store.fold import fold_staging
        notice, card, ref = self._active(
            "res", phone="+15550197",
            held_until=datetime.now(timezone.utc) + timedelta(hours=6))
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="incident closed")
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_type FROM spine.events WHERE "
                        "card_id = %s AND literal = 'notice.resolved'",
                        (card,))
            row = cur.fetchone()
        self.assertIsNotNone(row, "the ending never reached the chain — "
                                  "quarantined at fold, silently")
        self.assertEqual(row[0], "human")
        # and the per-row endings folded beside it.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.endpoint_suppressed' AND "
                        "payload->>'why' = 'notice_resolved'", (card,))
            per_row = cur.fetchone()[0]
        self.assertGreaterEqual(per_row, 1,
                                "the chain carries an aggregate and no "
                                "names — a verifier replaying it would "
                                "reconstruct the rows still queued")

    def test_EXPIRE_is_the_same_act_shape(self):
        notice, card, ref = self._active("exp", phone="+15550192")
        expire_notice(self.conn, tenant_id=T1, notice_id=notice,
                      actor_ref="ops-lead",
                      reason="the notice window ended with the incident "
                             "still monitored")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "expired")
        self.assertEqual(len(self._seal_of(card, "notice.expired")), 1)

    def test_WITHDRAW_and_REJECT_are_draft_side_acts(self):
        """(The rows-exist refusal in `_end_notice` is deliberately
        UNWITNESSED: rows are minted only inside run_send's dispatch
        transaction, and no path returns a rowed notice to a draft-side
        state — the guard is belt-and-suspenders for a state the machine
        cannot reach. The first version's name claimed a refusal it never
        witnessed.)"""
        # withdraw from draft: lawful.
        notice, card, ref = self._drafted("wd", phone="+15550193")
        withdraw_notice(self.conn, tenant_id=T1, notice_id=notice,
                        actor_ref="ops-lead", reason="superseded draft")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "withdrawn")
        self.assertEqual(len(self._seal_of(card, "notice.withdrawn")), 1)
        # reject from pending_approval: lawful.
        notice2, card2, _ = self._drafted("rej", phone="+15550194")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = "
                        "'pending_approval' WHERE notice_id = %s",
                        (notice2,))
        reject_notice(self.conn, tenant_id=T1, notice_id=notice2,
                      actor_ref="dean-rivera",
                      reason="the draft names the wrong building")
        self.assertEqual(len(self._seal_of(card2, "notice.rejected")), 1)

    def test_UNLAWFUL_moves_and_BLANK_actors_refuse(self):
        notice, card, ref = self._active("guard", phone="+15550195")
        # resolve twice: the second must refuse (no re-resolution).
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="done")
        with self.assertRaises(ValueError):
            resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                           actor_ref="ops-lead", reason="done again")
        # withdraw an ACTIVE notice: draft-side only.
        notice2, _, _ = self._active("res", phone="+15550196")
        with self.assertRaises(ValueError):
            withdraw_notice(self.conn, tenant_id=T1, notice_id=notice2,
                            actor_ref="ops-lead", reason="no")
        # a blank actor or reason is not an act.
        with self.assertRaises(ValueError):
            resolve_notice(self.conn, tenant_id=T1, notice_id=notice2,
                           actor_ref="  ", reason="x")
        with self.assertRaises(ValueError):
            resolve_notice(self.conn, tenant_id=T1, notice_id=notice2,
                           actor_ref="ops-lead", reason="")


if __name__ == "__main__":
    unittest.main()
