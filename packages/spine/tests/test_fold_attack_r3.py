"""ROUND THREE'S ATTACK ON #820 (the Fold, issue #482) composed with #806
(issue #651), #826 (issue #690 slice one) and the completion walk (#640), on
the exact head `e676e8f2`. Written by the round-three attacker, who built
none of it. Fictional data only (`example.edu`, the registry's seats).

Every case drives the product's public entries (the console's routes, her
door, her receipt's page) as the real logins: the application's socket is
admitted by `open_app_connection`, the fold's is `worker._connect_fold`. The
owner's connection only seeds a state no route reaches (each use says
FIXTURE) and reads the record.

THE FAILURE MODES NAMED BEFORE THESE WERE WRITTEN
  R1  a take-over is sealed with no keeper to date it: the act's own check
      (`appeal._stage_under_the_lock`) is witnessed for the answer only (the
      design attack's M1), so a take-over that stopped checking would seal at
      its transaction's start, unseen (round two of #806, its D2, come back
      for the take-over).
  R2  a keeper set to fire on REPLICA only, or emptied by a superuser, is
      not caught at the act, for the answer and the take-over alike.
  R3  the application's login names, steers or removes the moment the
      keeper sets, or disables, replaces or re-paths the keeper, through a
      road the maker's witnesses do not try: a temporary view's own column
      default, an INSTEAD rule, `DEFAULT` named in the column list, MERGE,
      `ON CONFLICT DO UPDATE`, its own trigger, `ALTER FUNCTION ... SET`,
      `SET ROLE` to the reader first, a shadow type or relation in its own
      temporary schema, or another campus by its own campus setting.

NAMED AFTER THE FIRST RUN OF R3 (each is its own case below)
  C1  BLOCKING: a view in the login's own temporary schema carries column
      defaults the login sets, and PostgreSQL applies them to the staging
      table without its column INSERT check, so the admitted login writes
      `created_at`, `staging_seq` and `folded`; C1b: the keeper then carries
      such a moment into her holder's sealed answer.
  R4  OPEN: the wait that refuses blind says a transaction is in flight.

Each case is red or marked on the head `e676e8f2`; R1, R2, R2b and R3 pass
there and turn red when the take-over stops checking (R1, R2, R2b) or a
road opens (R3)."""
import json
import unittest
import uuid
from datetime import timedelta

import psycopg

from packages.spine.tests import test_appeal_holder_answers as base
from packages.spine.tests.app_role_fixture import APP_DSN

T1, OPS, DEAN, OKAFOR = base.T1, base.OPS, base.DEAN, base.OKAFOR
KEEPER = "an_appeal_act_follows_its_appeal"
FN = "spine.an_appeal_act_follows_its_appeal()"


class _Keeper(base._Campus):

    def _disable(self, how="DISABLE"):
        """FIXTURE: the keeper's state changed by the table's owner side (a
        superuser here; a managed installer that grants itself the protected
        owner's SET edge is the other road), restored after."""
        self._q(f"ALTER TABLE spine.event_staging {how} TRIGGER {KEEPER}")
        self.addCleanup(self._q, "ALTER TABLE spine.event_staging ENABLE "
                                 f"ALWAYS TRIGGER {KEEPER}")

    def _empty(self):
        """FIXTURE: the keeper's body emptied in place (same OID, same
        owner), restored after from the catalog's own text."""
        [(src,)] = self._q("SELECT pg_get_functiondef(%s::regprocedure)", FN)
        self._q(f"CREATE OR REPLACE FUNCTION {FN} RETURNS trigger "
                "LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp AS "
                "$$BEGIN RETURN NEW; END$$")
        self.addCleanup(self._q, src)

    def _held_contest(self, tag):
        """Her contest, routed to OPS (the on-call) by her door."""
        self._on_call(OPS)
        mine = self._report(tag)
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not routed")
        return mine, aid


class AnActWithNoKeeperIsRefused(_Keeper):
    """R1 and R2: whatever removed the keeper, the take-over and the answer
    are refused 503 `record_unkept`, nothing is written, and her page is
    what it was."""

    def _refused_unkept(self, r):
        self.assertEqual(r.status_code, 503,
                         "an appeal act was accepted with no keeper to date "
                         "it: " + r.text)
        self.assertEqual(r.json()["detail"]["code"], "record_unkept", r.text)

    def test_R1_a_take_over_with_its_keeper_disabled_writes_nothing(self):
        mine, aid = self._held_contest("r1-take-unkept")
        before, page = self._written(), self._her_page(mine["receipt"])
        self._disable()
        self._refused_unkept(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "her page moved on a refusal")
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))

    def test_R2_a_keeper_that_fires_on_replica_only_is_caught_at_both_acts(self):  # noqa: E501
        mine, aid = self._held_contest("r2-replica-only")
        before = self._written()
        self._disable("ENABLE REPLICA")
        self._refused_unkept(self._take(OKAFOR, aid))
        self._refused_unkept(self._answer(OPS, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")

    def test_R2b_a_keeper_emptied_in_place_is_caught_at_both_acts(self):
        mine, aid = self._held_contest("r2b-emptied")
        before = self._written()
        self._empty()
        self._refused_unkept(self._take(OKAFOR, aid))
        self._refused_unkept(self._answer(OPS, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")


class TheLoginNamesNoMoment(_Keeper):
    """R3, as the application's real login, admitted."""

    def _app(self):
        from packages.spine.runtime_identity import open_app_connection
        app = open_app_connection(APP_DSN, T1)
        self.addCleanup(app.close)
        return app

    def _payload(self, appeal_id):
        return json.dumps({"appeal_id": appeal_id,
                           "_actor": {"type": "human", "ref": OPS}})

    def test_R3_no_road_names_a_moment_or_touches_the_keeper(self):
        app = self._app()
        card = app.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                           "RETURNING card_id", (T1,)).fetchone()[0]
        row = (T1, card, "appeal.answered", self._payload(str(uuid.uuid4())))
        four = "(tenant_id, card_id, literal, payload)"
        refused = {
            "DEFAULT named": [
                ("INSERT INTO spine.event_staging (tenant_id, card_id, "
                 "literal, payload, created_at) VALUES (%s, %s, %s, %s, "
                 "DEFAULT)", row)],
            "an INSTEAD rule": [
                ("CREATE TEMP VIEW sr AS SELECT * FROM spine.event_staging",
                 None),
                ("CREATE RULE r AS ON INSERT TO sr DO INSTEAD INSERT INTO "
                 "spine.event_staging (tenant_id, card_id, literal, payload, "
                 "created_at) VALUES (NEW.tenant_id, NEW.card_id, "
                 "NEW.literal, NEW.payload, now() - interval '1 day')", None),
                (f"INSERT INTO sr {four} VALUES (%s, %s, %s, %s)", row)],
            "MERGE naming the moment": [
                ("MERGE INTO spine.event_staging s USING (SELECT 1) x ON "
                 "false WHEN NOT MATCHED THEN INSERT (tenant_id, card_id, "
                 "literal, payload, created_at) VALUES (%s, %s, %s, %s, "
                 "now() - interval '1 day')", row)],
            "ON CONFLICT DO UPDATE": [
                (f"INSERT INTO spine.event_staging {four} VALUES (%s, %s, "
                 "%s, %s) ON CONFLICT (staging_id) DO UPDATE SET created_at "
                 "= now() - interval '1 day'", row)],
            "COPY": [(f"COPY spine.event_staging {four} FROM STDIN", None)],
            "disable": [(f"ALTER TABLE spine.event_staging DISABLE TRIGGER "
                         f"{KEEPER}", None)],
            "replica only": [(f"ALTER TABLE spine.event_staging ENABLE "
                              f"REPLICA TRIGGER {KEEPER}", None)],
            "drop": [(f"DROP TRIGGER {KEEPER} ON spine.event_staging",
                      None)],
            "replace": [(f"CREATE OR REPLACE FUNCTION {FN} RETURNS trigger "
                         "LANGUAGE plpgsql AS $$BEGIN RETURN NEW; END$$",
                         None)],
            "re-path": [(f"ALTER FUNCTION {FN} SET search_path = pg_temp, "
                         "pg_catalog", None)],
            "its own trigger": [(
                "CREATE TRIGGER zz BEFORE INSERT ON spine.event_staging FOR "
                f"EACH ROW EXECUTE FUNCTION {FN}", None)],
            "replica session": [("SET LOCAL session_replication_role = "
                                 "replica", None)],
            "untracked session": [("SET LOCAL track_activities = off",
                                   None)],
            "the sequence": [("SELECT setval('spine.event_staging_staging_"
                              "seq_seq', 1)", None)],
            "as the reader": [
                ("SET LOCAL ROLE spine_console_reader", None),
                (f"ALTER TABLE spine.event_staging DISABLE TRIGGER {KEEPER}",
                 None)],
        }
        for name, steps in refused.items():
            with self.subTest(road=name):
                with self.assertRaises(psycopg.Error) as caught:
                    with app.transaction():
                        for sql, params in steps:
                            app.execute(sql, params)
                self.assertIn(type(caught.exception).__name__,
                              ("InsufficientPrivilege",
                               "FeatureNotSupported"),
                              f"{name}: {caught.exception}")
        # what the login MAY do changes no moment: a shadow type and a
        # shadow relation in its own temporary schema, then a keyed row,
        # are dated by the clock under the keeper's pinned path
        with app.transaction():
            app.execute("CREATE DOMAIN pg_temp.text AS pg_catalog.text "
                        "CHECK (false)")
            app.execute("CREATE TEMP TABLE event_staging (tenant_id uuid, "
                        "payload jsonb, created_at timestamptz)")
            app.execute("INSERT INTO pg_temp.event_staging VALUES "
                        "(%s, %s, now() + interval '9 days')",
                        (T1, row[3]))
            ahead, start = app.execute(
                f"INSERT INTO spine.event_staging {four} VALUES (%s, %s, %s, "
                "%s) RETURNING created_at > clock_timestamp(), created_at > "
                "now()", row).fetchone()
            self.assertEqual((ahead, start), (False, True),
                             "a keyed row took a moment from the login's own "
                             "temporary objects")
            raise psycopg.Rollback()


class TheBlindWaitSaysWhy(_Keeper):
    """R4 (named after the first runs, before this test): the answer's wait
    now refuses when it cannot see (#482: activity untracked, or a role set
    on the session), and it refuses with `RECORD_UNSETTLED`, whose sentence
    says a transaction that began before her appeal has not finished. With
    nothing in flight that sentence is untrue, and "try again in a moment"
    never succeeds while the setting stands; #806's round four (E5, the
    reviewer's K9) holds each refusal's sentence true of its own cause in
    every case."""

    def _in_flight(self):
        """Every other transaction open in the database now (a transaction
        holds its virtual id's lock whether or not activity is tracked)."""
        [(n,)] = self._q(
            "SELECT count(*) FROM pg_locks WHERE locktype = 'virtualxid' "
            "AND granted AND pid <> pg_backend_pid()")
        return n

    @unittest.expectedFailure
    def test_OPEN_untracked_the_wait_s_refusal_names_its_own_cause(self):
        """EXPECTED_FAILURE: #TBD-blind-wait-says-why, the settle wait's refusal when it cannot see the database's transactions (activity untracked for the application's role, database or server, or a role set on the session) says so, never that a transaction which began before her appeal has not finished
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        from packages.spine import appeal
        # FIXTURE: an operator turns activity tracking off for the
        # application's role (the cure's own S1 condition)
        self._q("ALTER ROLE spine_app SET track_activities = off")
        self.addCleanup(self._q, "ALTER ROLE spine_app RESET "
                                 "track_activities")
        mine, aid = self._held_contest("r4-blind")
        self.assertEqual(self._in_flight(), 0, "fixture: a transaction is "
                         "in flight")
        r = self._answer(OPS, aid)
        self.assertEqual(self._in_flight(), 0, "fixture: a transaction is "
                         "in flight")
        self.assertEqual(r.status_code, 503, r.text)
        self.assertNotEqual(
            r.json()["detail"]["message"], appeal.RECORD_UNSETTLED,
            "with no transaction in flight, the seat was told that a "
            "transaction which began before her appeal has not finished, "
            "and to try again in a moment: " + r.text)


class TheLoginWritesWhatTheFoldWithholds(_Keeper):
    """C1 (found by the first run of R3's roads, then written as its own
    case): 0143 grants the application's login INSERT on four staging
    columns only, so that it can never name a staged row's moment
    (`created_at`) or sequence (`staging_seq`), the fold's order (store/
    fold.py seals `ORDER BY created_at, staging_seq`), nor mark a row
    `folded`, which the fold alone writes. A view in the login's own
    temporary schema (PUBLIC's TEMPORARY on the database, left in place)
    carries column DEFAULTS the login sets itself, and PostgreSQL applies a
    view's defaults to the base table without checking the base columns'
    INSERT privilege. So the admitted login writes all three: it dates a
    seat's act on her card an hour before her report and gives it sequence
    0, and the real fold seals that act ahead of her report; and it stages a
    second act already marked folded, which the fold never seals and which
    every reader of staging still counts."""

    def test_C1_a_temporary_view_s_defaults_write_the_columns_0143_withholds(self):  # noqa: E501
        from psycopg import sql
        from packages.spine.runtime_identity import open_app_connection
        app = open_app_connection(APP_DSN, T1)
        self.addCleanup(app.close)
        withheld = app.execute(
            "SELECT array_agg(c ORDER BY c) FROM unnest(ARRAY['created_at', "
            "'staging_seq', 'folded']) c WHERE NOT has_column_privilege("
            "'spine.event_staging', c, 'INSERT')").fetchone()[0]
        self.assertEqual(withheld, ["created_at", "folded", "staging_seq"],
                         "fixture: 0143 does not withhold the three columns")
        mine = self._report("c1-view-defaults")
        card = mine["card_id"]
        [(her_moment,)] = self._q(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received' "
            "AND NOT folded", T1, card)
        chosen = her_moment.replace(microsecond=0) - timedelta(hours=1)
        # the login's road: two views of the staging table in its own
        # temporary schema, each with defaults the login chose. A road the
        # database closes (no TEMPORARY, or a refused insert) writes nothing.
        roads = {
            "backdated": (OPS, [
                sql.SQL("ALTER VIEW backdated ALTER COLUMN created_at SET "
                        "DEFAULT {}").format(sql.Literal(chosen)),
                "ALTER VIEW backdated ALTER COLUMN staging_seq SET DEFAULT "
                "0"]),
            "prefolded": (DEAN, [
                "ALTER VIEW prefolded ALTER COLUMN folded SET DEFAULT "
                "true"]),
        }
        acts = {}
        for view, (seat, defaults) in roads.items():
            try:
                with app.transaction():
                    app.execute(f"CREATE TEMP VIEW {view} AS SELECT * FROM "
                                "spine.event_staging")
                    for statement in defaults:
                        app.execute(statement)
                    acts[view] = app.execute(
                        f"INSERT INTO {view} (tenant_id, card_id, literal, "
                        "payload) VALUES (%s, %s, 'notice.approved', %s) "
                        "RETURNING staging_id",
                        (T1, card, json.dumps({
                            "notice_id": str(uuid.uuid4()),
                            "_actor": {"type": "human", "ref": seat}}))
                    ).fetchone()[0]
            except psycopg.errors.InsufficientPrivilege:
                pass   # the road is closed: nothing was written by it
        def kept(view):
            if view not in acts:
                return (None, None, False)
            [row] = self._q(
                "SELECT created_at, staging_seq, folded FROM "
                "spine.event_staging WHERE tenant_id = %s AND staging_id = "
                "%s", T1, acts[view])
            return row
        (at, seq, _f), (_a, _s, folded) = kept("backdated"), kept("prefolded")
        # one beat of the deployment's real pair: the fold seals what is
        # staged, in its order
        self._beat()
        chain = self._q(
            "SELECT seq, literal, actor_ref FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY seq", T1, card)
        sealed = [(s, lit, ref if ref in (OPS, DEAN) else "her")
                  for s, lit, ref in chain]
        wrote = [what for what, did in (
            (f"created_at (an hour before her report: {at})", at == chosen),
            (f"staging_seq ({seq})", seq == 0),
            ("folded (true at insert)", folded)) if did]
        self.assertEqual(
            wrote, [],
            "the application's admitted login wrote the staging columns "
            f"0143 withholds from it: {wrote}; the real fold then sealed her "
            f"card's chain as {sealed} (the act staged folded, {DEAN}'s, "
            f"reached the chain: {any(r == DEAN for _s, _l, r in sealed)})")


    def test_C1b_the_keeper_carries_a_moment_the_login_chose_into_her_answer(self):  # noqa: E501
        """The round-three keeper keeps a moment a row already names and
        dates an appeal's answer by the newest moment staged for it: a row
        the login stages for HER appeal through its view, dated thirty days
        ahead, becomes the moment of her holder's sealed answer."""
        from psycopg import sql
        from packages.spine.runtime_identity import open_app_connection
        mine, aid = self._held_contest("c1b-carried")
        app = open_app_connection(APP_DSN, T1)
        self.addCleanup(app.close)
        clock = app.execute("SELECT clock_timestamp()").fetchone()[0]
        chosen = (clock + timedelta(days=30)).replace(microsecond=0)
        try:
            with app.transaction():
                app.execute("CREATE TEMP VIEW ahead AS SELECT * FROM "
                            "spine.event_staging")
                app.execute(sql.SQL("ALTER VIEW ahead ALTER COLUMN "
                                    "created_at SET DEFAULT {}").format(
                                        sql.Literal(chosen)))
                app.execute(
                    "INSERT INTO ahead (tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s, 'report.stale_escalated', %s)",
                    (T1, mine["card_id"], json.dumps({
                        "kind": "appeal_unanswered", "appeal_id": aid,
                        "_actor": {"type": "system_job",
                                   "ref": "escalation.sweep"}})))
        except psycopg.errors.InsufficientPrivilege:
            pass   # the road is closed: nothing was written by it
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 200, r.text)
        [(answered,)] = self._q(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'appeal.answered' AND payload->>'appeal_id' = %s",
            T1, aid)
        self.assertNotEqual(
            answered, chosen,
            "her holder's sealed answer is dated by a moment the "
            f"application's login chose, thirty days ahead: {answered}")
