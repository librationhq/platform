"""M5a — THE RELEASE (ruling ④, THE THIRTEENTH COUNCIL, 2026-08-27).

§5.8's handoff sub-machine existed complete in the statespec and the
store's I2 CHECK since 0002/0003 — and had NO PERFORMERS past `engaged`,
so no emergency card in this platform's history had ever reached a
terminal. These witnesses hold the two new performers to the ruling:
the machine records exactly what it did (the rendered deflection IS the
contact attempt), and only a NAMED human's acknowledgment releases the
hold. The last witness is the first emergency card ever to terminate.
"""
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.errors import CheckViolation  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import dispose_not_campus  # noqa: E402
from packages.spine.triage.release import confirm_handoff  # noqa: E402

#: this module's own campus — claimed nowhere else in the suite.
T = "00000000-0000-4000-8000-0000000000ee"


class OverlayRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'overlay-release-campus', "
                "'Overlay Release Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING", (T,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _card(self, overlay: str, base: str = "triage_review") -> str:
        card = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, card_id, base, "
                "overlay) VALUES (%s, %s, %s, %s)",
                (T, card, base, overlay))
        return card

    def _overlay(self, card: str) -> str:
        with self.conn.cursor() as cur:
            cur.execute("SELECT overlay FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T, card))
            return cur.fetchone()[0]

    # ── the wall, still a wall ────────────────────────────────────────
    def test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE(self):
        """I2 is untouched by this movement: an engaged card cannot be
        disposed — the wall this arc RELEASES lawfully, never removes.

        **R-1 (2026-09-24, door 4471 A3): TWO walls now, each pinned.** The
        engine reads the real card, so the statespec's own
        `terminals_unblocked` refuses the disposal first (a `ValueError`
        naming the overlay, where the CHECK's `CheckViolation` used to be
        the first refusal); and 0003's `overlay_blocks_terminals` still
        stands behind it, driven by a write that skips the engine."""
        for held in ("engaged", "contact_attempted"):
            card = self._card(held)
            # ~~with self.assertRaises(CheckViolation, msg=held):~~ (R-1)
            with self.assertRaises(ValueError, msg=held) as caught:
                dispose_not_campus(self.conn, tenant_id=T, card_id=card,
                                   actor_ref="op.reyes",
                                   reason="wrong campus entirely")
            self.assertIn(f"the emergency overlay ({held})",
                          str(caught.exception))
            with self.assertRaises(CheckViolation, msg=held):
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.cards SET base = "
                                "'closed_not_campus' WHERE tenant_id = %s "
                                "AND card_id = %s", (T, card))

    # ── the human release ─────────────────────────────────────────────
    def test_the_handoff_needs_a_NAME_and_a_REASON(self):
        card = self._card("contact_attempted")
        with self.assertRaises(ValueError):
            confirm_handoff(self.conn, tenant_id=T, card_id=card,
                            actor_ref="  ", reason="reached dispatch")
        with self.assertRaises(ValueError):
            confirm_handoff(self.conn, tenant_id=T, card_id=card,
                            actor_ref="op.reyes", reason="")
        self.assertEqual(self._overlay(card), "contact_attempted",
                         "a refused confirmation must move nothing")

    def test_the_handoff_refuses_every_WRONG_state_with_the_state_NAMED(self):
        """§5.8's order is engaged → contact_attempted →
        handoff_confirmed; confirming a handoff on a card whose
        deflection never rendered would record an acknowledgment of a
        contact that never happened."""
        for wrong in ("none", "engaged", "handoff_confirmed"):
            card = self._card(wrong)
            with self.assertRaises(ValueError) as ctx:
                confirm_handoff(self.conn, tenant_id=T, card_id=card,
                                actor_ref="op.reyes",
                                reason="person confirmed with dispatch")
            self.assertIn(wrong, str(ctx.exception),
                          "the refusal must name the ACTUAL state")
            self.assertEqual(self._overlay(card), wrong)

    def test_the_handoff_RELEASES_and_seals_the_operators_own_name(self):
        card = self._card("contact_attempted")
        confirm_handoff(self.conn, tenant_id=T, card_id=card,
                        actor_ref="op.reyes",
                        reason="member confirmed EMS arrived on scene")
        self.assertEqual(self._overlay(card), "handoff_confirmed")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.handoff_confirmed'", (T, card))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1)
        payload = rows[0][0]
        self.assertEqual(payload["by"], "op.reyes")
        # "human" is 0002's ratified actor vocabulary — a first cut
        # staged (and this witness pinned!) "operator", and the row
        # quarantined at the fold; the through-the-fold witness below
        # holds the whole journey now.
        self.assertEqual(payload["_actor"],
                         {"type": "human", "ref": "op.reyes"})

    def test_a_SECOND_confirmation_is_refused_not_resealed(self):
        """The CAS is the dedup: handoff_confirmed is not
        contact_attempted, so a duplicate acknowledgment cannot enter
        the INSERT-only chain."""
        card = self._card("contact_attempted")
        confirm_handoff(self.conn, tenant_id=T, card_id=card,
                        actor_ref="op.reyes", reason="EMS confirmed")
        with self.assertRaises(ValueError):
            confirm_handoff(self.conn, tenant_id=T, card_id=card,
                            actor_ref="op.chen", reason="me too")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.handoff_confirmed'", (T, card))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_the_handoff_seal_REACHES_THE_PERMANENT_CHAIN(self):
        """**THE M5a DOOR'S BLOCKING 1, WITNESSED THROUGH THE FOLD.** The
        first cut staged `_actor.type = "operator"` — a word outside
        0002's ratified vocabulary — and the door DROVE the consequence:
        the row QUARANTINED at the fold ({'sealed': 0, 'quarantined': 1}),
        the hold released anyway, and the platform kept no sealed record
        of who released an emergency hold. Staging is not the record;
        the CHAIN is. This folds the real writer's real shape and reads
        the sealed row back. RED against the corpse."""
        from packages.spine.store.fold import fold_staging
        card = self._card("contact_attempted")
        confirm_handoff(self.conn, tenant_id=T, card_id=card,
                        actor_ref="op.reyes",
                        reason="dispatch confirmed the transfer")
        out = fold_staging(self.conn, tenant_id=T)
        self.assertEqual(out["quarantined"], 0,
                         "the handoff seal POISONED at the fold — the "
                         "release left no permanent record, the exact "
                         "corpse the door drove")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT actor_type, actor_ref FROM spine.events WHERE "
                "tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.handoff_confirmed'", (T, card))
            rows = cur.fetchall()
        self.assertEqual(rows, [("human", "op.reyes")],
                         "the chain must carry the releasing human's own "
                         "name under the ratified actor vocabulary")

    def test_a_blank_reason_dies_at_the_MODEL_edge(self):
        """The door's #4: a bare `str` let a blank reason past the model
        to come back as a mislabeled 409. The bound is the model's now."""
        from pydantic import ValidationError
        from packages.spine.api.console_api import HandoffIn
        with self.assertRaises(ValidationError):
            HandoffIn(reason="")
        with self.assertRaises(ValidationError):
            HandoffIn(reason="x" * 513)

    # ── the first emergency card ever to terminate ────────────────────
    def test_the_FIRST_emergency_card_EVER_to_TERMINATE(self):
        """Before M5a this sequence was IMPOSSIBLE at the store: every
        card that ever engaged the overlay was terminal-locked for life,
        because nothing moved the axis past `engaged`. The full lawful
        arc — held → rendered(machine) → handed off(human) → disposed
        (human) — now closes an emergency card with a name at every
        step."""
        card = self._card("engaged")
        # the machine's half is exercised end-to-end in test_api via the
        # member surface; here the axis value it produces is minted
        # directly so this witness stays one-process and store-focused.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET overlay = 'contact_attempted' "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND overlay = 'engaged'", (T, card))
            self.assertEqual(cur.rowcount, 1)
        confirm_handoff(self.conn, tenant_id=T, card_id=card,
                        actor_ref="op.reyes",
                        reason="member reached 911 while on the line")
        dispose_not_campus(self.conn, tenant_id=T, card_id=card,
                           actor_ref="op.reyes",
                           reason="city property — forwarded to the city")
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, overlay FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T, card))
            base, overlay = cur.fetchone()
        self.assertEqual((base, overlay),
                         ("closed_not_campus", "handoff_confirmed"),
                         "the hold released and the card CLOSED — the "
                         "first emergency termination in the platform's "
                         "life")


if __name__ == "__main__":
    unittest.main()
