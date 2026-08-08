"""Q-25 (ruled card 7) — THE GRAVEST SWITCH KEEPS A NAMED HUMAN.

The door refused the first cut for a reason worth carrying at the top of
the file: the episode log was written by `set_freeze` and by nothing
else, so "every freeze is an EPISODE" was true of one caller and false of
the database. These witnesses are aimed at the BIND (0083's triggers) —
the bare-SQL flip that names nobody is refused BY THE SCHEMA, and the
bare-SQL flip that DOES name a human writes its own episode with no
Python anywhere near it.

Two doors later they are also aimed at the two stores being the SAME
mechanism: an episode is a TRANSITION on both, written after the row
lands, and the name on the row is the name of an act — a write that
moves nothing records nothing and re-signs nothing.
"""
import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
T = db_util.TENANT
GLOBAL_ON = ("UPDATE spine.send_policy SET value = '{\"frozen\": true}' "
             "WHERE policy_key = 'global_send_freeze'")
#: the PLATFORM switch written the way a real upsert writes it — the shape
#: the third door used, and the one `set_freeze` uses on the campus store.
GLOBAL_UPSERT = ("INSERT INTO spine.send_policy (policy_key, value, "
                 "ratified_by, ratified_at) VALUES ('global_send_freeze', "
                 "%s::jsonb, 'the upsert probe', '2026-08-08') ON CONFLICT "
                 "(policy_key) DO UPDATE SET value = EXCLUDED.value")


class FreezeEpisodes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))

    @classmethod
    def tearDownClass(cls):
        set_freeze(cls.conn, actor_ref="dean-rivera",
                   reason="test cleanup: lift", frozen=False)
        cls.conn.close()
        db_util.stop_db()

    def _q(self, sql, *p):
        with self.conn.cursor() as cur:
            cur.execute(sql, p); return cur.fetchall()

    def _named(self, actor, why, sql, *p):
        """A bare-SQL write under a DECLARED name — no `set_freeze`
        anywhere, so whatever the log ends up holding is the schema's
        doing and not a caller's. LOCAL, like the real writer's."""
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.freeze_actor',%s,true),"
                        " set_config('app.freeze_reason',%s,true)",
                        (actor, why))
            cur.execute(sql, p)

    def _refused(self, exc, message, sql, *p):
        """A refusal is witnessed by its OWN words: a probe that dies for
        a reason it did not name is an empty witness (the harness's
        `named=` law, in Python)."""
        with self.assertRaisesRegex(exc, message), self.conn.cursor() as cur:
            cur.execute(sql, p)

    def test_a_throw_is_attributable_and_lift_is_history_not_erasure(self):
        # an episode is a TRANSITION since the re-door's cure, so this
        # witness seats the world it means to measure: a sibling witness
        # leaves the switch thrown, and throwing an already-thrown
        # switch moves nothing, records nothing, and would have left
        # this test asserting over one row instead of two.
        set_freeze(self.conn, actor_ref="ops-lead",
                   reason="seat the switch open for the throw below",
                   frozen=False)
        set_freeze(self.conn, actor_ref="dean-rivera",
                   reason="suspected bad audience join", frozen=True)
        self.assertEqual(self._q(
            "SELECT value->>'frozen' FROM spine.send_policy WHERE "
            "policy_key='global_send_freeze'")[0][0], "true")
        set_freeze(self.conn, actor_ref="ops-lead",
                   reason="join verified; lifting", frozen=False)
        # this throw's OWN episodes: a sibling witness also flips the
        # global switch, and a probe that reads "the first row in the
        # table" measures whichever test ran first.
        eps = self._q("SELECT action, actor_ref, reason, tenant_id FROM "
                      "spine.send_freeze_episodes WHERE scope='global' AND "
                      "reason IN ('suspected bad audience join',"
                      "'join verified; lifting') ORDER BY at")
        self.assertGreaterEqual(len(eps), 2, "history, not overwrite")
        self.assertEqual(eps[0][:2], ("frozen", "dean-rivera"))
        self.assertEqual(eps[-1][:2], ("unfrozen", "ops-lead"))
        # a GLOBAL episode belongs to no campus: the scope and the tenant
        # column say the same thing, and 0083's CHECK ties them together.
        self.assertEqual([e[3] for e in eps], [None] * len(eps),
                         "a global freeze was recorded as some campus's")

    def test_a_bare_sql_flip_without_a_named_human_is_REFUSED(self):
        """THE DOOR'S FINDING, as a witness. Both stores, because the
        first cut left both wide open to any connection."""
        set_freeze(self.conn, actor_ref="dean-rivera", reason="drill: seat "
                   "the row so the UPDATE below is not vacuous",
                   frozen=False, tenant_id=T)
        for sql in (GLOBAL_ON,
                    "UPDATE spine.tenant_send_freeze SET frozen = true "
                    f"WHERE tenant_id = '{T}'",
                    "INSERT INTO spine.tenant_send_freeze (tenant_id, "
                    f"frozen) VALUES ('{T}', true)",
                    # the INSERT arm of the GLOBAL store, which the first
                    # bind missed: DELETE the ratified row and INSERT a
                    # frozen one and the switch is thrown by an UPDATE
                    # that never happened. (The refusal beats the primary
                    # key here because a BEFORE trigger runs ahead of the
                    # uniqueness check — the row never reaches the index.)
                    "INSERT INTO spine.send_policy (policy_key, value, "
                    "ratified_by, ratified_at) VALUES ('global_send_"
                    "freeze', '{\"frozen\": true}', 'nobody at all', "
                    "'2026-08-08')"):
            self._refused(psycopg.errors.RaiseException,
                          "the gravest switch is never anonymous", sql)

    def test_a_named_bare_sql_flip_WRITES_THE_EPISODE_ITSELF(self):
        """The bind, proven the only way it can be: no `set_freeze` in
        this test at all. The GUCs are declared, the state is flipped by
        hand, and the episode is there because the SCHEMA wrote it."""
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.freeze_actor','night-ops',"
                        "true), set_config('app.freeze_reason','probe: "
                        "the bind is real',true)")
            cur.execute(GLOBAL_ON)
        eps = self._q("SELECT scope, action, reason, tenant_id FROM "
                      "spine.send_freeze_episodes WHERE actor_ref="
                      "'night-ops'")
        self.assertEqual(eps, [("global", "frozen", "probe: the bind is "
                                "real", None)],
                         "the flip landed and no episode followed it — "
                         "the log is a claim about callers again")

    def test_a_whitespace_actor_is_refused_by_the_schema(self):
        """`length(actor_ref) > 0` admitted a single space, and a space
        is not a human anyone can be held to. The Python check PASSES it
        (a space is truthy); the house register refuses it."""
        with self.assertRaisesRegex(psycopg.errors.CheckViolation,
                                    "actor_ref"):
            set_freeze(self.conn, actor_ref="   ", frozen=True,
                       reason="a space is not a name")

    def test_a_write_that_does_not_FLIP_the_switch_writes_no_episode(self):
        """The re-door's other half: the bind fired per STATEMENT, so a
        version bump or a re-stated reason — a write leaving `frozen`
        exactly where it found it — recorded a freeze that never
        happened. Both stores, and NOT vacuous: the bumped versions
        prove the writes landed and were passed over deliberately."""
        for tenant in (None, T):
            set_freeze(self.conn, actor_ref="ops-lead", frozen=False,
                       reason="seat both switches open before the no-op "
                              "writes", tenant_id=tenant)
        versions = ("SELECT (SELECT version FROM spine.send_policy WHERE "
                    "policy_key='global_send_freeze'), (SELECT version "
                    f"FROM spine.tenant_send_freeze WHERE tenant_id='{T}')")
        before = self._q(versions)[0]
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.freeze_actor','no-flip-"
                        "probe',true), set_config('app.freeze_reason',"
                        "'probe: this write moves nothing',true)")
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"frozen\": false}' WHERE policy_key = "
                        "'global_send_freeze'")
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = "
                        "false WHERE tenant_id = %s", (T,))
        self.assertEqual(self._q(versions)[0], tuple(v + 1 for v in before),
                         "the no-op writes never landed — 0068 bumps the "
                         "version on ANY update, so an unmoved version "
                         "means this witness measured nothing")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.send_freeze_episodes "
                    "WHERE actor_ref = 'no-flip-probe'")[0][0], 0,
            "a write that moved no switch was recorded as a freeze — the "
            "log is counting statements again, not transitions")

    def test_an_unnamed_throw_is_refused(self):
        for actor, reason in (("", "x"), ("dean", "")):
            with self.assertRaisesRegex(ValueError, "never anonymous"):
                set_freeze(self.conn, actor_ref=actor, reason=reason,
                           frozen=True)

    def test_the_episode_log_is_history(self):
        set_freeze(self.conn, actor_ref="dean-rivera", reason="drill",
                   frozen=True, tenant_id=T)
        set_freeze(self.conn, actor_ref="dean-rivera", reason="drill done",
                   frozen=False, tenant_id=T)
        # the row carries the ruling's named mechanism; the log carries
        # the episode, scoped to the campus whose switch moved.
        self.assertEqual(
            self._q("SELECT frozen, thrown_by, reason FROM "
                    "spine.tenant_send_freeze WHERE tenant_id=%s", T)[0],
            (False, "dean-rivera", "drill done"))
        self.assertEqual(
            self._q("SELECT DISTINCT scope, tenant_id::text FROM "
                    "spine.send_freeze_episodes WHERE reason IN "
                    "('drill','drill done')"), [("tenant", T)])
        # EDITED, DELETED, TRUNCATED — all three, each by the record's
        # own sentence. (Rows exist by now, so no probe is vacuous.)
        for sql in ("DELETE FROM spine.send_freeze_episodes",
                    "UPDATE spine.send_freeze_episodes SET actor_ref='x'",
                    "TRUNCATE spine.send_freeze_episodes"):
            self._refused(psycopg.errors.RaiseException,
                          "a freeze episode is history", sql)

    def test_three_tenant_acts_are_EXACTLY_three_episodes(self):
        """THE RE-DOOR'S FINDING, as a witness: one campus throw wrote
        TWO episodes. `set_freeze` upserts, so the BEFORE INSERT fired,
        the conflict was found, and the BEFORE UPDATE fired again — the
        history of a campus's gravest switch said it moved twice as often
        as it did. Exact and ordered on purpose: `>=` and DISTINCT are
        how the double-count read as green the first time."""
        set_freeze(self.conn, actor_ref="count-seed", tenant_id=T,
                   reason="seat the campus switch open before counting",
                   frozen=False)
        for frozen, why in ((True, "count: throw"),
                            (False, "count: lift"),
                            (True, "count: throw again")):
            set_freeze(self.conn, actor_ref="count-probe", reason=why,
                       frozen=frozen, tenant_id=T)
        self.assertEqual(
            self._q("SELECT action, reason, scope FROM "
                    "spine.send_freeze_episodes WHERE actor_ref = "
                    "'count-probe' ORDER BY at"),
            [("frozen", "count: throw", "tenant"),
             ("unfrozen", "count: lift", "tenant"),
             ("frozen", "count: throw again", "tenant")],
            "three acts on the campus switch did not leave exactly three "
            "episodes in order — either one upsert wrote two, or a write "
            "that moved nothing wrote one")

    # ── THE THIRD DOOR'S FINDINGS: the campus store's cure was never
    #    carried to the PLATFORM store, and the row could be re-signed by
    #    a write that moved nothing. ──

    def test_one_GLOBAL_upsert_is_EXACTLY_one_episode(self):
        """The re-door's campus finding, one table over and unfixed: the
        platform switch still wrote its episode from the BEFORE seats, so
        `INSERT … ON CONFLICT DO UPDATE` fired the INSERT seat, found the
        conflict, fired the UPDATE seat, and ONE flip entered the history
        TWICE. Exact, not `>=` — the double-count read green that way
        once already."""
        set_freeze(self.conn, actor_ref="ops-lead", frozen=False,
                   reason="seat the platform switch open before the upsert")
        self._named("upsert-probe", "probe: one upsert is one episode",
                    GLOBAL_UPSERT, '{"frozen": true}')
        self.assertEqual(
            self._q("SELECT scope, action, tenant_id FROM "
                    "spine.send_freeze_episodes WHERE actor_ref = "
                    "'upsert-probe'"), [("global", "frozen", None)],
            "one upsert of the platform switch did not leave exactly one "
            "episode — both BEFORE seats wrote for a single flip")
        # …and the SAME upsert again, value unchanged: nothing moved, so
        # nothing is recorded. NOT vacuous — 0068 bumps the version on any
        # update, so the bump proves the write landed and was passed over.
        version = ("SELECT version FROM spine.send_policy WHERE "
                   "policy_key = 'global_send_freeze'")
        before = self._q(version)[0][0]
        self._named("upsert-probe", "probe: this upsert moves nothing",
                    GLOBAL_UPSERT, '{"frozen": true}')
        self.assertEqual(self._q(version)[0][0], before + 1,
                         "the second upsert never landed — this witness "
                         "measured nothing")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.send_freeze_episodes "
                    "WHERE actor_ref = 'upsert-probe'")[0][0], 1,
            "a write that left the platform switch where it found it was "
            "recorded as a freeze")
        set_freeze(self.conn, actor_ref="ops-lead", frozen=False,
                   reason="probe done; leaving the switch as it was found")

    def test_an_ON_CONFLICT_DO_NOTHING_records_NOTHING(self):
        """The same finding's worse half: a BEFORE INSERT seat fires for a
        row that never lands. `DO NOTHING` left the platform switch
        exactly where it was and still wrote 'frozen' into the history —
        the gravest control in the system claimed thrown, with no state
        anywhere behind the claim."""
        set_freeze(self.conn, actor_ref="ops-lead", frozen=False,
                   reason="seat the platform switch open before the "
                          "conflict")
        self._named("do-nothing-probe", "probe: this row never lands",
                    "INSERT INTO spine.send_policy (policy_key, value, "
                    "ratified_by, ratified_at) VALUES ('global_send_"
                    "freeze', '{\"frozen\": true}', 'nobody at all', "
                    "'2026-08-08') ON CONFLICT (policy_key) DO NOTHING")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.send_freeze_episodes "
                    "WHERE actor_ref = 'do-nothing-probe'")[0][0], 0,
            "an INSERT that never landed was recorded as a freeze")
        self.assertEqual(self._q(
            "SELECT value->>'frozen' FROM spine.send_policy WHERE "
            "policy_key='global_send_freeze'")[0][0], "false",
            "the state moved after all — this witness measured the wrong "
            "thing, and the episode above would have been honest")

    def test_a_NON_FLIP_write_leaves_the_TRUE_THROWER_standing(self):
        """The row's `thrown_by` is the name of an ACT, so only an act may
        write it. `set_freeze` upserts `thrown_by = EXCLUDED.thrown_by`, so
        a second person re-stating a freeze that is already live took the
        row's signature while the log still named the human who actually
        threw it — the switch and its own history disagreeing about who
        did the thing."""
        set_freeze(self.conn, actor_ref="ops-lead", tenant_id=T,
                   reason="seat the campus switch open", frozen=False)
        set_freeze(self.conn, actor_ref="dean-rivera", tenant_id=T,
                   reason="the act: suspected bad audience join",
                   frozen=True)
        version = ("SELECT version FROM spine.tenant_send_freeze WHERE "
                   "tenant_id = %s")
        before = self._q(version, T)[0][0]
        set_freeze(self.conn, actor_ref="intern-fixture", tenant_id=T,
                   reason="re-stating a freeze that is already live",
                   frozen=True)
        # NOT vacuous: 0068 bumps the version on any update, so the bump
        # proves the re-statement LANDED and was passed over deliberately.
        self.assertEqual(self._q(version, T)[0][0], before + 1,
                         "the re-statement never landed — this witness "
                         "measured nothing")
        self.assertEqual(
            self._q("SELECT frozen, thrown_by, reason FROM "
                    "spine.tenant_send_freeze WHERE tenant_id=%s", T)[0],
            (True, "dean-rivera", "the act: suspected bad audience join"),
            "a write that moved nothing re-signed the campus switch")
        # and the row and the log name the SAME human for that one act.
        self.assertEqual(
            self._q("SELECT actor_ref FROM spine.send_freeze_episodes "
                    "WHERE scope='tenant' AND tenant_id=%s "
                    "ORDER BY at DESC LIMIT 1", T)[0][0], "dean-rivera",
            "the row's thrower and the last episode's actor are two "
            "different people for one throw")

    def test_the_campus_SWITCH_is_LIFTED_not_DELETED(self):
        """Q-25's ruling says the history is never DELETEd, and that was
        true of the LOG and false of the SWITCH: dropping the campus row
        lifted the freeze silently (the fence reads a missing row as NOT
        frozen) and took the thrower's name with it."""
        set_freeze(self.conn, actor_ref="dean-rivera", tenant_id=T,
                   reason="a row must exist for a DELETE to be refused",
                   frozen=True)
        for sql in (f"DELETE FROM spine.tenant_send_freeze WHERE tenant_id"
                    f" = '{T}'", "TRUNCATE spine.tenant_send_freeze"):
            self._refused(psycopg.errors.RaiseException,
                          "an unfreeze is an UPDATE to false", sql)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.tenant_send_freeze WHERE "
                    "tenant_id=%s", T)[0][0], 1,
            "the campus switch row is gone — the refusals above refused "
            "nothing")
        set_freeze(self.conn, actor_ref="dean-rivera", tenant_id=T,
                   reason="probe done; lifting the way an unfreeze is done",
                   frozen=False)


if __name__ == "__main__":
    unittest.main()
