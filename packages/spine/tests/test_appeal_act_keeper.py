"""THE DATABASE DATES AN APPEAL'S ACT, AND THE ACT CHECKS IT (issue #651;
issue #858). Failure modes: the slice's FAILURE-MODES list (F1-F14).

#806 dates a seat's answer and take-over under the appeal's lock with the later
of the clock and the newest moment already staged for that appeal, so the fold
seals an appeal's acts in the order they took its lock. Here the schema holds
that rule for every writer (`spine.an_appeal_act_follows_its_appeal`, 0143),
only on a row that arrives with the insert's own default moment, and each act
checks the moment it was given (`appeal._stage_under_the_lock`): a keeper gone,
disabled, emptied or set to fire on replica only is refused at the act,
nothing written. And the answer's wait for older transactions refuses, with
its own words, when the database is not tracking the activity it waits on.

Every witness drives the public entries: her report and her contest
(`POST /api/reports` with her receipt), the console's answer and take-over
routes in a signed-in fictional seat's session, and her page (`GET
/r/{receipt}`). States are built by rows and DDL of the owner (the keeper's
state, a restored row, a row ahead of the clock), never by speed.

Every identity, campus and seat is fictional (the fictional campus registry's
seats; `example.edu`)."""
import json
import uuid
from datetime import timedelta

from packages.spine.tests import test_appeal_holder_answers as base

T1, SOLO = base.T1, base.SOLO
OPS, DEAN, OKAFOR = base.OPS, base.DEAN, base.OKAFOR
KEEPER = "an_appeal_act_follows_its_appeal"
#: The walk's own copies of the refusals' words, never the product's
#: constants: the new one (#858) and the one it must not reuse.
UNTRACKED = ("The database is not tracking its activity, so who may answer "
             "this appeal cannot be read. Nothing was written; an operator "
             "must turn tracking back on.")
UNSETTLED = ("Who may answer this appeal cannot be read yet: a database "
             "transaction that began before this appeal was opened has not "
             "finished. Nothing was written; try again in a moment.")
UNKEPT = ("The record could not date this act in its appeal's order. Nothing "
          "was written.")


class _Keeper(base._Campus):

    def _held(self, tag):
        """Her contest of her report, held by the on-call (ops-lead)."""
        self._on_call(OPS)
        mine = self._report(tag)
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        return mine, aid

    def _moments(self, aid, literal=None):
        return [m for lit, m in self._q(
            "SELECT literal, created_at FROM spine.event_staging WHERE "
            "tenant_id = %s AND payload->>'appeal_id' = %s "
            "ORDER BY created_at, staging_seq", T1, aid)
            if literal is None or lit == literal]

    def _clock(self):
        return self._q("SELECT clock_timestamp()")[0][0]

    def _refused_unkept(self, r):
        self.assertEqual(r.status_code, 503, "an act was accepted with no "
                         "keeper to date it: " + r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "record_unkept", "message": UNKEPT})


class KeeperGone(_Keeper):
    """F1, F2: the keeper removed in each way an owner can remove it."""

    def test_M1_an_answer_whose_keeper_is_gone_is_refused_and_writes_nothing(self):  # noqa: E501
        """The design attacker's M1, on this tree."""
        mine, aid = self._held("m1-keeper-gone")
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

    def _both_refused(self, tag, remove, restore):
        """The answer by her holder and the take-over by a seat she does not
        contest, each refused `record_unkept`, nothing written, her page
        byte for byte unchanged, her appeal still listed."""
        mine, aid = self._held(tag)
        before, page = self._written(), self._her_page(mine["receipt"])
        remove()
        self.addCleanup(restore)
        self._refused_unkept(self._answer(OPS, aid))
        self._refused_unkept(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "her page moved on a refusal")
        self.assertIsNotNone(self._listed(OPS, aid),
                             "her appeal left the seats' list")
        restore()
        self.assertEqual(self._take(OKAFOR, aid).status_code, 200,
                         "fixture: the act does not walk once restored")

    def test_R1_the_keeper_disabled_refuses_the_answer_and_the_take_over(self):  # noqa: E501
        self._both_refused(
            "r1-disabled",
            lambda: self._q("ALTER TABLE spine.event_staging DISABLE "
                            f"TRIGGER {KEEPER}"),
            lambda: self._q("ALTER TABLE spine.event_staging ENABLE ALWAYS "
                            f"TRIGGER {KEEPER}"))

    def test_R2_the_keeper_emptied_in_place_refuses_both(self):
        [(definition,)] = self._q(
            f"SELECT pg_get_functiondef('spine.{KEEPER}()'::regprocedure)")
        self._both_refused(
            "r2-emptied",
            lambda: self._q(
                f"CREATE OR REPLACE FUNCTION spine.{KEEPER}() RETURNS "
                "trigger LANGUAGE plpgsql SET search_path = pg_catalog, "
                "pg_temp AS $$ BEGIN RETURN NEW; END $$"),
            lambda: self._q(definition))

    def test_R2b_the_keeper_set_to_fire_on_replica_only_refuses_both(self):
        self._both_refused(
            "r2b-replica",
            lambda: self._q("ALTER TABLE spine.event_staging ENABLE REPLICA "
                            f"TRIGGER {KEEPER}"),
            lambda: self._q("ALTER TABLE spine.event_staging ENABLE ALWAYS "
                            f"TRIGGER {KEEPER}"))


class KeeperBounds(_Keeper):
    """F3-F8: what the keeper does, and what it never touches."""

    def test_M2_a_seat_s_restored_take_over_still_bars_it_from_her_later_contest(self):  # noqa: E501
        """The design attacker's M2, on this tree: a data-only restore's
        COPY names the moment, and the keeper keeps it."""
        self._on_call(OPS)
        mine = self._report("m2-restored")
        card = mine["card_id"]
        aid = self._contest(mine)["appeal_id"]
        [(since,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                             "tenant_id = %s AND appeal_id = %s", T1, aid)
        earlier, moment = str(uuid.uuid4()), since - timedelta(hours=1)
        # FIXTURE: the load step of a data-only restore: an earlier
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
        self.assertEqual(self._moments(earlier), [moment],
                         "the restore's moment was rewritten")

    def test_K2_an_answer_is_dated_after_its_appeal_and_never_before_its_clock(self):  # noqa: E501
        mine, aid = self._held("k2-dated")
        clock = self._clock()
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 200, r.text)
        [answered] = self._moments(aid, "appeal.answered")
        self.assertGreaterEqual(answered, clock, "the answer was dated "
                                "before the clock it was given")
        self.assertEqual(max(self._moments(aid)), answered,
                         "the answer is not the appeal's last act")

    def test_K3_a_moment_ahead_on_her_appeal_is_inherited_never_passed_over(self):  # noqa: E501
        """#813's GROUND, documented, not cured. A row of her appeal dated a
        day ahead (a clock that ran ahead and stepped back; 0131's ceiling)
        is inherited by the appeal's later acts, never passed over: #806's
        own rule keeps the appeal's order whatever the clock did. Its known
        cost, that the seat which answered her first contest can answer
        her second once the clock passes the inherited moment (the
        attacker's K13), is #813's and stays marked there."""
        mine, aid = self._held("k3-ahead")
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '1 day')",
                T1, mine["card_id"], json.dumps({
                    "kind": "appeal_unanswered", "appeal_id": aid,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}))
        [ahead] = self._moments(aid, "report.stale_escalated")
        self.assertEqual(self._take(DEAN, aid).status_code, 200)
        self.assertEqual(self._answer(DEAN, aid).status_code, 200)
        taken = [m for m in self._moments(aid, "appeal.routed")
                 if m >= ahead]
        [answered] = self._moments(aid, "appeal.answered")
        self.assertEqual(len(taken), 1, "the take-over passed over a moment "
                         "her appeal already holds")
        self.assertGreaterEqual(answered, taken[0],
                                "the answer was dated before the take-over")

    def test_K4_another_campus_s_rows_naming_her_appeal_drag_nothing(self):
        mine, aid = self._held("k4-campus")
        [(far_card,)] = self._q("INSERT INTO spine.cards (tenant_id) VALUES "
                                "(%s) RETURNING card_id", SOLO, tenant=SOLO)
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '7 days')",
                SOLO, far_card, json.dumps({
                    "kind": "appeal_unanswered", "appeal_id": aid,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}), tenant=SOLO)
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        [answered] = self._moments(aid, "appeal.answered")
        self.assertLess(answered, self._clock() + timedelta(minutes=1),
                        "her answer was dragged to another campus's moment")

    def test_K4b_another_appeal_s_rows_on_her_card_drag_nothing(self):
        mine, aid = self._held("k4b-appeal")
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '1 day')",
                T1, mine["card_id"], json.dumps({
                    "kind": "appeal_unanswered",
                    "appeal_id": str(uuid.uuid4()),
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}))
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        [answered] = self._moments(aid, "appeal.answered")
        self.assertLess(answered, self._clock() + timedelta(minutes=1),
                        "her answer was dragged to another appeal's moment")

    def test_K6_a_loader_s_supplied_moment_is_never_touched(self):
        mine, aid = self._held("k6-loader")
        other = str(uuid.uuid4())
        [(moment,)] = self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'appeal.answered', %s, "
            "now() - interval '3 days') RETURNING created_at",
            T1, mine["card_id"], json.dumps({
                "appeal_id": other, "outcome": "covered",
                "reason": "Fictional: restored.",
                "_actor": {"type": "human", "ref": DEAN}}))
        self.assertEqual(self._moments(other), [moment])
        self.assertLess(moment, self._clock() - timedelta(days=2),
                        "the loader's moment was re-dated")

    def test_K7_her_opening_and_the_machine_s_route_keep_their_own_moment(self):  # noqa: E501
        mine, aid = self._held("k7-untouched")
        [(opened_at,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                                 "tenant_id = %s AND appeal_id = %s", T1, aid)
        self.assertEqual(self._moments(aid, "appeal.opened"), [opened_at])
        self.assertEqual(self._moments(aid, "appeal.routed"), [opened_at],
                         "the machine's route was re-dated")


class BlindWait(_Keeper):
    """F9, F10 (#858): the wait refuses with its own words when it cannot see
    the activity it waits on, and every other refusal keeps its words."""

    def _untracked(self):
        # FIXTURE: an operator turns activity tracking off for the login the
        # product connects as; every session it opens from here on starts
        # with it off (the test's own owner connection is already open)
        [(login,)] = self._q("SELECT current_user::text")
        self._q(f'ALTER ROLE "{login}" SET track_activities = off')
        self.addCleanup(self._q, f'ALTER ROLE "{login}" RESET '
                                 "track_activities")

    def _refused_untracked(self, r):
        self.assertEqual(r.status_code, 503, "an act settled while its wait "
                         "could see no activity: " + r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "activity_untracked", "message": UNTRACKED})
        self.assertNotIn("retry-after", {k.lower() for k in r.headers},
                         "the refusal sends the seat to a retry")

    def test_B1_untracked_the_answer_is_refused_with_its_own_words(self):
        mine, aid = self._held("b1-untracked")
        before, page = self._written(), self._her_page(mine["receipt"])
        self._untracked()
        self._refused_untracked(self._answer(OPS, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)

    def test_B2_untracked_the_take_over_is_refused_with_its_own_words(self):
        mine, aid = self._held("b2-untracked")
        before = self._written()
        self._untracked()
        self._refused_untracked(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")

    def test_B3_tracked_the_wait_keeps_its_own_refusal_and_words(self):
        """With tracking on nothing changes: an act begun before her contest
        and still in flight is waited for, then told as unsettled, in the
        unchanged words, with its `Retry-After`; committed, the answer
        walks."""
        self._on_call(OPS)
        mine = self._report("b3-tracked")
        act = self._connection(autocommit=False)
        act.execute("SELECT now()")   # its transaction has begun
        aid = self._contest(mine)["appeal_id"]
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "record_unsettled", "message": UNSETTLED})
        self.assertEqual(r.headers.get("retry-after"), "5")
        act.commit()
        self.assertEqual(self._answer(OPS, aid).status_code, 200)

