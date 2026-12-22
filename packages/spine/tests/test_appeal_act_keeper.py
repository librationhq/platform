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
import os
import threading
import time
import uuid
from datetime import timedelta
from unittest import mock

import psycopg
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_holder_answers as base

T1, SOLO = base.T1, base.SOLO
OPS, DEAN, OKAFOR = base.OPS, base.DEAN, base.OKAFOR
KEEPER = "an_appeal_act_follows_its_appeal"
#: The walk's own copies of the refusals' words, never the product's
#: constants: the new ones (#858) and the one they must not reuse.
#: `activity_untracked` is shown in ONE state since #865's round three: the
#: wait's own session (a new connection per request) does not track, so the
#: setting is off for its login, its database, the server or its
#: connection, and an operator's setting is the remedy. (Round two's
#: ~~"The database is not tracking every session's activity, ... an
#: operator must restore tracking for every session."~~ was also shown for
#: another session's transaction, where no setting reaches it: round two's
#: finding X1. Round one's words are true again of the one state left.)
UNTRACKED = ("The database is not tracking its activity, so who may answer "
             "this appeal cannot be read. Nothing was written; an operator "
             "must turn tracking back on.")
#: `start_unread`: another session of this database holds, across two of
#: the wait's polls, a transaction that shows no start (begun untracked; or
#: its start never recorded, though it tracks again; or a WAL sender's). It
#: clears when that transaction ends, so it carries `Retry-After` as
#: `record_unsettled` does.
UNREAD = ("Who may answer this appeal cannot be read yet: an open database "
          "transaction does not show when it began. Nothing was written; try "
          "again in a moment, and if it persists, an operator must end that "
          "transaction.")
UNSETTLED = ("Who may answer this appeal cannot be read yet: a database "
             "transaction that began before this appeal was opened has not "
             "finished. Nothing was written; try again in a moment.")
#: (round one: ~~"The record could not date this act in its appeal's order.
#: Nothing was written."~~: it named no one to act, and a retry does not
#: clear a missing keeper)
UNKEPT = ("The record could not date this act in its appeal's order. Nothing "
          "was written; an operator must repair how the record dates acts.")


def _owner_session(*, dbname=None, untracked=False, in_transaction=False):
    """A new owner's session on the class's own cluster (`base._Campus`
    builds the class's database): on this database or `dbname`, tracking
    off when `untracked`. Module-level, for the fixtures below."""
    dsn = make_conninfo(db_util.DSN, **({"dbname": dbname} if dbname else {}),
                        **({"options": "-c track_activities=off"}
                           if untracked else {}))
    return psycopg.connect(dsn, autocommit=not in_transaction)


def _a_new_session_shows(setting):
    """What a session started now reads for `setting`: the server's value
    once the postmaster has reloaded (it signals every backend as it
    does)."""
    with _owner_session() as fresh:
        return fresh.execute(f"SHOW {setting}").fetchone()[0]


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
        # no retry clears a missing keeper: an operator must act
        self.assertNotIn("retry-after", {k.lower() for k in r.headers},
                         "the unkept refusal sends the seat to a retry")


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
        page, before = self._her_page(mine["receipt"]), self._written()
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
    """Issue #814 / migration 0169: per-card advisory fence + `clock_timestamp()`
    replaces database-wide `pg_stat_activity` polling. Even with
    `track_activities = off` (role, server reload, or untracked session),
    idle/unrelated transactions never block answers; a pre-open uncommitted
    write on her card STILL holds `appeal.card_fence` (`503 card_busy`, then
    `403 contested` on commit); a pre-open tx that writes AFTER `answer` is
    dated by `clock_timestamp()` AFTER `appeal.opened` and `appeal.answered`;
    and disabling, dropping, or setting replica-only on ANY of 0169's three
    triggers refuses both `answer` and `take-over` with `503 record_unkept`
    (no `Retry-After`, nothing written)."""

    FENCE_TRIGGERS = (
        ("spine.event_staging", "appeal_card_act_fence"),
        ("spine.escalation_tasks", "appeal_card_escalation_fence"),
        ("spine.assignment_states", "appeal_card_assignment_fence"),
    )

    def _product_login(self):
        return conninfo_to_dict(os.environ["SPINE_DATABASE_URL"])["user"]

    def _untracked(self):
        login = self._product_login()
        self._q(f'ALTER ROLE "{login}" SET track_activities = off')
        self.addCleanup(self._q, f'ALTER ROLE "{login}" RESET '
                                 "track_activities")

    def _refused_card_busy(self, r):
        from packages.spine import appeal
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "card_busy", "message": appeal.CARD_HELD})
        self.assertEqual(r.headers.get("retry-after"),
                         str(int(appeal.SETTLE_SECONDS)))

    def _stage_free_act(self, conn, card_id, seat):
        conn.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, card_id, json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": seat}})))

    def test_B1_untracked_role_does_not_block_unrelated_answer_and_still_fences_card(self):  # noqa: E501
        """With `track_activities = off` on the product login, an unrelated
        open transaction does NOT refuse her holder (200 OK), while an
        uncommitted pre-open write on her card STILL holds `appeal.card_fence`
        (`503 card_busy`, writing nothing) and bars `OPS` on commit."""
        self._untracked()
        # 1. Idle/unrelated open tx never blocks answer
        mine, aid = self._held("b1-untracked-idle")
        unrelated = _owner_session(untracked=True, in_transaction=True)
        self.addCleanup(unrelated.close)
        unrelated.execute("SELECT now()")
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        unrelated.rollback()

        # 2. Pre-open uncommitted write on her card still fences answer & take-over
        self._on_call(OPS)
        mine2 = self._report("b1-untracked-fenced")
        act = _owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act.close)
        self._stage_free_act(act, mine2["card_id"], OPS)
        aid2 = self._contest(mine2)["appeal_id"]
        page, before = self._her_page(mine2["receipt"]), self._written()
        self._refused_card_busy(self._answer(OPS, aid2))
        self._refused_card_busy(self._take(OKAFOR, aid2))
        self.assertEqual(self._written(), before, "a busy refusal wrote")
        self.assertEqual(self._her_page(mine2["receipt"]), page)
        act.commit()
        self._refused(self._answer(OPS, aid2), 403, "contested", OPS, False)
        self.assertEqual(self._take(OKAFOR, aid2).status_code, 200)
        self.assertEqual(self._answer(OKAFOR, aid2).status_code, 200)

    def test_B2_untracked_pre_open_tx_writing_after_answer_is_dated_after_both(self):  # noqa: E501
        """An untracked tx that began before `open_appeal` and touches nothing
        until after `answer` never blocks `OPS`, and 0169 dates its later write
        by `clock_timestamp()` strictly AFTER `appeal.opened` and
        `appeal.answered`."""
        self._on_call(OPS)
        mine = self._report("b2-untracked-late-write")
        act = _owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act.close)
        act.execute("SELECT now()")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        self._stage_free_act(act, mine["card_id"], OPS)
        act.commit()
        [(after_both,)] = self._q(
            "SELECT s.created_at > o.created_at "
            "AND s.created_at > ans.created_at "
            "FROM spine.event_staging s, spine.event_staging o, "
            "spine.event_staging ans "
            "WHERE s.tenant_id = %s AND s.card_id = %s "
            "AND s.literal = 'notice.approved' "
            "AND o.tenant_id = %s AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = %s "
            "AND ans.tenant_id = %s AND ans.literal = 'appeal.answered' "
            "AND ans.payload->>'appeal_id' = %s",
            T1, mine["card_id"], T1, aid, T1, aid)
        self.assertTrue(after_both)

    def test_F0169_disabling_dropping_or_replica_only_any_0169_trigger_refuses_record_unkept(self):  # noqa: E501
        """Disabling, dropping, or setting replica-only on ANY of migration
        0169's three triggers refuses BOTH `answer` and `take-over` with
        `503 record_unkept` and NO `Retry-After`, writing nothing."""
        for table, tg in self.FENCE_TRIGGERS:
            for mode in ("disable", "replica", "drop"):
                with self.subTest(table=table, trigger=tg, mode=mode):
                    mine, aid = self._held(f"f0169-{tg}-{mode}")
                    page, before = (self._her_page(mine["receipt"]),
                                    self._written())
                    [(tgdef,)] = self._q(
                        "SELECT pg_get_triggerdef(oid) FROM pg_trigger "
                        "WHERE tgrelid = %s::regclass AND tgname = %s",
                        table, tg)
                    if mode == "disable":
                        self._q(f"ALTER TABLE {table} DISABLE TRIGGER {tg}")
                        restore = lambda t=table, n=tg: self._q(
                            f"ALTER TABLE {t} ENABLE ALWAYS TRIGGER {n}")
                    elif mode == "replica":
                        self._q(
                            f"ALTER TABLE {table} ENABLE REPLICA TRIGGER {tg}")
                        restore = lambda t=table, n=tg: self._q(
                            f"ALTER TABLE {t} ENABLE ALWAYS TRIGGER {n}")
                    else:
                        self._q(f"DROP TRIGGER {tg} ON {table}")

                        def restore(d=tgdef, t=table, n=tg):
                            self._q(d)
                            self._q(f"ALTER TABLE {t} ENABLE ALWAYS TRIGGER {n}")
                    self.addCleanup(restore)
                    self._refused_unkept(self._answer(OPS, aid))
                    self._refused_unkept(self._take(OKAFOR, aid))
                    self.assertEqual(self._written(), before, "a refusal wrote")
                    self.assertEqual(self._her_page(mine["receipt"]), page)
                    self.assertIsNotNone(self._listed(OPS, aid))
                    restore()
                    self.assertEqual(self._take(OKAFOR, aid).status_code, 200)

    def test_W5_untracked_or_unkept_an_answered_or_unknown_appeal_keeps_its_reply(self):  # noqa: E501
        """Answered -> 409 and unknown -> 404 hold before `_hold_cards` even
        when tracking is off or a 0169 trigger is disabled."""
        mine, aid = self._held("w5-replies")
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        self._untracked()
        self._q("ALTER TABLE spine.event_staging DISABLE TRIGGER "
                "appeal_card_act_fence")
        self.addCleanup(self._q, "ALTER TABLE spine.event_staging ENABLE "
                        "ALWAYS TRIGGER appeal_card_act_fence")
        self.assertEqual(self._answer(OPS, aid).status_code, 409)
        self.assertEqual(self._answer(OPS, str(uuid.uuid4())).status_code,
                         404)

