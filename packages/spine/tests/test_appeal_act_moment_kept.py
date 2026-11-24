"""Stage 7 attack: the moment of an appeal act, kept by the database.

Written by the attacker of candidate E (issue #482 composed with #651), to
fail first on E as DESIGN.md writes it. Each state is built by rows and
DDL, never by the machine's speed. Fictional data only.

M1  the keeper removed (here disabled by the owner, which the Fold's guard
    does not see): a seat's answer must be refused and write nothing, not
    sealed with its transaction's start (round two's D2 come back).
M2  a seat's take-over of an earlier contest on her card, loaded with its
    own moment as a data-only restore loads it (COPY naming created_at):
    the seat stays one she contests, and neither takes over nor answers
    her later contest."""
import json
import uuid
from datetime import timedelta

from packages.spine.tests import test_appeal_holder_answers as base

T1, OPS, DEAN = base.T1, base.OPS, base.DEAN
KEEPER = "an_appeal_act_follows_its_appeal"


class MomentKept(base._Campus):

    def test_M1_an_answer_whose_keeper_is_gone_is_refused_and_writes_nothing(self):  # noqa: E501
        self._on_call(OPS)
        mine = self._report("m1-keeper-gone")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[1], OPS, "fixture: not routed")
        before = self._written()
        self._q(f"ALTER TABLE spine.event_staging DISABLE TRIGGER {KEEPER}")
        self.addCleanup(self._q, "ALTER TABLE spine.event_staging ENABLE "
                                 f"ALWAYS TRIGGER {KEEPER}")
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 503,
                         "an answer was accepted with no keeper to date it: "
                         + r.text)
        self.assertEqual(r.json()["detail"]["code"], "record_unkept")
        self.assertEqual(self._written(), before, "a refusal wrote")

    def test_M2_a_seat_s_restored_take_over_still_bars_it_from_her_later_contest(self):  # noqa: E501
        self._on_call(OPS)
        mine = self._report("m2-restored")
        card = mine["card_id"]
        aid = self._contest(mine)["appeal_id"]
        [(since,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                             "tenant_id = %s AND appeal_id = %s", T1, aid)
        earlier, moment = str(uuid.uuid4()), since - timedelta(hours=1)
        # FIXTURE: the load step of a data-only restore (pg_restore
        # --data-only into the schema the migrations build): an earlier
        # contest's take-over by dean-rivera on her card, with its moment
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            with cur.copy("COPY spine.event_staging (tenant_id, card_id, "
                          "literal, payload, created_at) FROM STDIN") as cp:
                cp.write_row((T1, card, "appeal.routed", json.dumps({
                    "appeal_id": earlier, "to": DEAN, "from": None,
                    "reason": "Fictional: the desk had it.",
                    "_actor": {"type": "human", "ref": DEAN}}), moment))
        took = self._take(DEAN, aid)
        answered = self._answer(DEAN, aid)
        self.assertEqual(
            (took.status_code, answered.status_code, self._row(aid)[3]),
            (403, 403, None),
            "the seat whose act she contests took her contest over and "
            "answered it: " + took.text + " " + answered.text)
        self.assertEqual(took.json()["detail"]["code"], "contested")
        self.assertEqual(self._q(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
            "AND payload->>'appeal_id' = %s", T1, earlier), [(moment,)],
            "the restore's moment was rewritten")
