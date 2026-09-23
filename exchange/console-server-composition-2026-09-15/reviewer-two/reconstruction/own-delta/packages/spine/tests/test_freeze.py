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
moves nothing is REFUSED BY NAME on both, so it records nothing and
re-signs nothing because it never happens.

And a fourth door later they are aimed at what "moved" MEANS for a row
that ARRIVES: the fence reads a store with no row (send.py's two
COALESCEs), and it reads the two in opposite directions — so seating a
brand-new campus OPEN moves nothing, while a brand-new campus that
arrives FROZEN is the throw. Which is also why the fixtures below SEAT
through `_seat` rather than calling `set_freeze` twice: seating is not
an act, and since the cure the schema can tell.

And a FIFTH door later they are aimed at the absence itself. The fourth
door's arrival test was a reading of a store's ABSENCE, and on the
PLATFORM store that absence could be MANUFACTURED — nothing stopped a
`DELETE FROM spine.send_policy WHERE policy_key = 'global_send_freeze'`,
so a delete-then-insert walked in as a "lift" no human threw. The cure
is the guards the campus store already had, so the witnesses split in
two: the platform row's DELETE, TRUNCATE and re-key are REFUSED BY NAME
(and its arrival is therefore not a case any more — it cannot happen),
and the campus row's arrival test grows its second half, because an
arrival that moves nothing is a non-act like any other and is refused
with the same sentence.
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
#: campuses that exist ONLY for the arrival witness. It needs a freeze
#: store with NO ROW, and the campus switch may never be DELETEd — so the
#: rowless campus has to be a fresh one, not a cleared one. `refused` is
#: the fifth door's half: an arrival that moves nothing is a non-act.
ARRIVALS = (("00000000-0000-4000-8000-0000000000a1", "arrives-open",
             False, True, []),
            ("00000000-0000-4000-8000-0000000000a2", "arrives-frozen",
             True, False, [("frozen",)]))
#: the re-key target. Deliberately NOT a real campus: the guard refuses
#: the write before the foreign key ever looks, which is the point — a
#: re-key is refused for being one, not for where it was aimed.
OTHER_CAMPUS = "00000000-0000-4000-8000-0000000000ff"
#: the platform store's re-key target. Both directions are probed, and
#: `quiet_hours` (0075, re-worded by 0082) is the other end: a REAL
#: ratified policy row being renamed into the switch, not a phantom.
OTHER_KEY = "not_the_switch_at_all"


class FreezeEpisodes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls._seat(False, why="test cleanup: lift")
        cls.conn.close()
        db_util.stop_db()

    @classmethod
    def _seat(cls, frozen, tenant_id=None, why="seat the switch for a witness"):
        """A SEAT, not an ACT — and since cure 4 the schema knows the
        difference: a write that puts a switch where it already is is
        REFUSED BY NAME, so a witness that needs a known world asks
        first and writes only what has to move. The question is asked
        the way THE FENCE asks it (send.py's two COALESCEs), which is
        also the only reading under which a store with no row has an
        answer at all: no campus row = NOT FROZEN, no platform row =
        FROZEN."""
        with cls.conn.cursor() as cur:
            if tenant_id is None:
                cur.execute("SELECT COALESCE((SELECT (value->>'frozen')"
                            "::boolean FROM spine.send_policy WHERE "
                            "policy_key='global_send_freeze'), true)")
            else:
                cur.execute("SELECT COALESCE((SELECT f.frozen FROM "
                            "spine.tenant_send_freeze f WHERE "
                            "f.tenant_id=%s), false)", (tenant_id,))
            if cur.fetchone()[0] is frozen:
                return
        set_freeze(cls.conn, actor_ref="fixture-seat", reason=why,
                   frozen=frozen, tenant_id=tenant_id)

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
        # switch is now REFUSED — which would have left this test dying
        # on its own fixture instead of measuring the throw.
        self._seat(False, why="seat the switch open for the throw below")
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
                      "'join verified; lifting') ORDER BY at, episode_seq")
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
        self._seat(False, T, why="drill: seat the row so the UPDATE below "
                                 "is not vacuous")
        self._seat(False, why="drill: and the platform switch, so the "
                              "GLOBAL_ON below is a real flip")
        for sql in (GLOBAL_ON,
                    "UPDATE spine.tenant_send_freeze SET frozen = true "
                    f"WHERE tenant_id = '{T}'",
                    "INSERT INTO spine.tenant_send_freeze (tenant_id, "
                    f"frozen) VALUES ('{T}', true)"):
            self._refused(psycopg.errors.RaiseException,
                          "the gravest switch is never anonymous", sql)
        # THE FIFTH DOOR TOOK THE FOURTH CASE AWAY, and the deletion is
        # the point. The PLATFORM store's INSERT arm was guarded here by
        # name, because DELETE-the-ratified-row-then-INSERT-a-frozen-one
        # throws the switch with an UPDATE that never happened. That
        # sequence is now refused AT THE DELETE (the witness below), so
        # the row is always there and this INSERT can only ever be a
        # duplicate key — which is a refusal the schema already had.
        # Witnessed anyway, and by its own name: the seat that used to
        # answer here is gone, so something has to still be answering.
        self._refused(psycopg.errors.UniqueViolation, "send_policy_pkey",
                      "INSERT INTO spine.send_policy (policy_key, value, "
                      "ratified_by, ratified_at) VALUES ('global_send_"
                      "freeze', '{\"frozen\": true}', 'nobody at all', "
                      "'2026-08-08')")

    def test_a_named_bare_sql_flip_WRITES_THE_EPISODE_ITSELF(self):
        """The bind, proven the only way it can be: no `set_freeze` in
        this test at all (the seat is a fixture, not the act). The GUCs
        are declared, the state is flipped by hand, and the episode is
        there because the SCHEMA wrote it."""
        self._seat(False, why="seat the platform switch open before the "
                              "bare-SQL throw")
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
        (a space is truthy); the house register refuses it — on the
        EPISODE the AFTER seat writes, which is why the switch has to be
        seated open first or a non-flip refusal would answer instead.

        **RE-GRADED 2026-08-20 — "the Python check PASSES it" IS NO LONGER
        TRUE, and that is the point.** `set_freeze`'s actor leg was
        `if not actor_ref` — bare truthiness, no `strip()` at all, on the
        gravest switch in the product — so a single space, a zero-width
        space and a byte-order mark all armed it and only the schema stood
        behind them. The leg now asks `has_visible_character`, so the guard
        refuses FIRST and the register is never reached through this door.
        The register is still the thing this test is about, so it is now
        driven DIRECTLY: a witness whose subject moved up a layer is
        re-pointed at its subject, never deleted. Both halves are asserted,
        in the order a value meets them.
        """
        self._seat(False, why="seat the platform switch open so the "
                              "register is what refuses below")
        # (1) THE GUARD, which now stands in front — the covenant's own
        # sentence, not a schema error a caller cannot read.
        with self.assertRaisesRegex(ValueError, "never anonymous"):
            set_freeze(self.conn, actor_ref="   ", frozen=True,
                       reason="a space is not a name")
        # (2) THE REGISTER, still refusing on its own, driven at the table
        # so this proves the schema and not the guard in front of it.
        with self.assertRaisesRegex(psycopg.errors.CheckViolation,
                                    "actor_ref"):
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.send_freeze_episodes "
                    "(scope, tenant_id, action, actor_ref, reason) VALUES "
                    "('global', NULL, 'frozen', '   ', "
                    "'a space is not a name')")

    def test_a_write_that_does_not_FLIP_the_switch_is_REFUSED_BY_NAME(self):
        """The re-door's other half, and then the FOURTH door's ruling on
        the cure for it. The bind first fired per STATEMENT, so a version
        bump or a re-stated reason — a write leaving `frozen` exactly
        where it found it — recorded a freeze that never happened. The
        cure passed such writes over silently, which threw away the words
        of whoever wrote them. Now they are REFUSED, on BOTH stores, and
        the switch's version does not move either — the write does not
        happen at all."""
        for tenant in (None, T):
            self._seat(False, tenant, why="seat both switches open before "
                                          "the no-op writes")
        versions = ("SELECT (SELECT version FROM spine.send_policy WHERE "
                    "policy_key='global_send_freeze'), (SELECT version "
                    f"FROM spine.tenant_send_freeze WHERE tenant_id='{T}')")
        before = self._q(versions)[0]
        for sql in ("UPDATE spine.send_policy SET value = "
                    "'{\"frozen\": false}' WHERE policy_key = "
                    "'global_send_freeze'",
                    f"UPDATE spine.tenant_send_freeze SET frozen = false "
                    f"WHERE tenant_id = '{T}'"):
            with self.assertRaisesRegex(
                    psycopg.errors.RaiseException,
                    "already where you are putting it",
                    msg="a write that moved no switch was swallowed — the "
                        "human's stated reason went nowhere and nothing "
                        "said so"):
                self._named("no-flip-probe", "probe: this write moves "
                            "nothing", sql)
        self.assertEqual(self._q(versions)[0], before,
                         "a refused write still bumped a version — 0068's "
                         "trigger ran, so the refusal came too late")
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
        self._seat(False, T, why="seat the campus switch open before the "
                                 "drill")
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
        # The causal pointer FK answers a bare TRUNCATE first. CASCADE
        # passes that dependency check and still reaches the unchanged
        # history guard; verify both refusals with existing rows.
        self._refused(psycopg.errors.FeatureNotSupported,
                      "cannot truncate a table referenced in a foreign key constraint",
                      "TRUNCATE spine.send_freeze_episodes")
        for sql in ("DELETE FROM spine.send_freeze_episodes",
                    "UPDATE spine.send_freeze_episodes SET actor_ref='x'",
                    "TRUNCATE spine.send_freeze_episodes CASCADE"):
            self._refused(psycopg.errors.RaiseException,
                          "a freeze episode is history", sql)

    def test_three_tenant_acts_are_EXACTLY_three_episodes(self):
        """THE RE-DOOR'S FINDING, as a witness: one campus throw wrote
        TWO episodes. `set_freeze` upserts, so the BEFORE INSERT fired,
        the conflict was found, and the BEFORE UPDATE fired again — the
        history of a campus's gravest switch said it moved twice as often
        as it did. Exact and ordered on purpose: `>=` and DISTINCT are
        how the double-count read as green the first time."""
        self._seat(False, T, why="seat the campus switch open before "
                                 "counting")
        for frozen, why in ((True, "count: throw"),
                            (False, "count: lift"),
                            (True, "count: throw again")):
            set_freeze(self.conn, actor_ref="count-probe", reason=why,
                       frozen=frozen, tenant_id=T)
        self.assertEqual(
            self._q("SELECT action, reason, scope FROM "
                    "spine.send_freeze_episodes WHERE actor_ref = "
                    "'count-probe' ORDER BY at, episode_seq"),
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
        self._seat(False, why="seat the platform switch open before the "
                              "upsert")
        self._named("upsert-probe", "probe: one upsert is one episode",
                    GLOBAL_UPSERT, '{"frozen": true}')
        self.assertEqual(
            self._q("SELECT scope, action, tenant_id FROM "
                    "spine.send_freeze_episodes WHERE actor_ref = "
                    "'upsert-probe'"), [("global", "frozen", None)],
            "one upsert of the platform switch did not leave exactly one "
            "episode — both BEFORE seats wrote for a single flip")
        # …and the SAME upsert again, value unchanged: the conflict arm is
        # an UPDATE that moves nothing, so since cure 4 it is REFUSED by
        # name rather than passed over — and the version proves it never
        # landed, where before it proved that it had.
        version = ("SELECT version FROM spine.send_policy WHERE "
                   "policy_key = 'global_send_freeze'")
        before = self._q(version)[0][0]
        with self.assertRaisesRegex(psycopg.errors.RaiseException,
                                    "already where you are putting it"):
            self._named("upsert-probe", "probe: this upsert moves nothing",
                        GLOBAL_UPSERT, '{"frozen": true}')
        self.assertEqual(self._q(version)[0][0], before,
                         "the refused upsert bumped the version anyway — "
                         "part of it landed")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.send_freeze_episodes "
                    "WHERE actor_ref = 'upsert-probe'")[0][0], 1,
            "a write that left the platform switch where it found it was "
            "recorded as a freeze")
        self._seat(False, why="probe done; leaving the switch as it was "
                              "found")

    def test_an_ON_CONFLICT_DO_NOTHING_records_NOTHING(self):
        """The same finding's worse half: a BEFORE INSERT seat fires for a
        row that never lands. `DO NOTHING` left the platform switch
        exactly where it was and still wrote 'frozen' into the history —
        the gravest control in the system claimed thrown, with no state
        anywhere behind the claim."""
        self._seat(False, why="seat the platform switch open before the "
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

    def test_a_NON_FLIP_re_statement_is_REFUSED_and_the_THROWER_stands(self):
        """The row's `thrown_by` is the name of an ACT, so only an act may
        write it. `set_freeze` upserted `thrown_by = EXCLUDED.thrown_by`,
        so a second person re-stating a freeze that is already live took
        the row's signature while the log still named the human who
        actually threw it — the switch and its own history disagreeing
        about who did the thing. The cure held the old name and dropped
        the new one; the FOURTH door ruled that a deviation: the second
        person's words were discarded and nobody told them. So the
        re-statement is REFUSED BY NAME, and the true thrower stands for
        the stronger reason — the write never happened."""
        self._seat(False, T, why="seat the campus switch open")
        set_freeze(self.conn, actor_ref="dean-rivera", tenant_id=T,
                   reason="the act: suspected bad audience join",
                   frozen=True)
        version = ("SELECT version FROM spine.tenant_send_freeze WHERE "
                   "tenant_id = %s")
        before = self._q(version, T)[0][0]
        with self.assertRaisesRegex(psycopg.errors.RaiseException,
                                    "already where you are putting it"):
            set_freeze(self.conn, actor_ref="intern-fixture", tenant_id=T,
                       reason="re-stating a freeze that is already live",
                       frozen=True)
        self.assertEqual(self._q(version, T)[0][0], before,
                         "the refused re-statement bumped the version "
                         "anyway — it landed and was merely ignored")
        self.assertEqual(
            self._q("SELECT frozen, thrown_by, reason FROM "
                    "spine.tenant_send_freeze WHERE tenant_id=%s", T)[0],
            (True, "dean-rivera", "the act: suspected bad audience join"),
            "a write that moved nothing re-signed the campus switch")
        # and the row and the log name the SAME human for that one act.
        self.assertEqual(
            self._q("SELECT actor_ref FROM spine.send_freeze_episodes "
                    "WHERE scope='tenant' AND tenant_id=%s "
                    "ORDER BY at DESC, episode_seq DESC LIMIT 1", T)[0][0],
            "dean-rivera",
            "the row's thrower and the last episode's actor are two "
            "different people for one throw")

    def test_an_ARRIVING_row_is_read_the_way_the_FENCE_reads_it(self):
        """THE FOURTH DOOR'S FINDING. The cure before this one called an
        arriving row a transition BY ARRIVING, so the first row a campus
        ever gets recorded an episode whatever it said: seating a
        brand-new campus at `frozen = false` — which changes nothing
        about that campus — entered its history as an UNFREEZE that never
        happened, and the apply harness's own seeding probe manufactured
        exactly one. A store with no row is not a store with no STATE.
        The FENCE reads the absence (send.py's two COALESCEs), so the
        arrival test is the fence's reading: a campus row that arrives
        FROZEN is the throw, and one that arrives OPEN moves nothing —
        and since the FIFTH door, moving nothing is REFUSED BY NAME on
        this arm too, exactly as it is on an UPDATE. The platform half of
        this witness is gone with the path it measured: that store's row
        can no longer be absent, so it can no longer arrive (see
        `test_the_PLATFORM_SWITCH_is_LIFTED_not_DELETED`)."""
        for tenant, slug, frozen, refused, episodes in ARRIVALS:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic) VALUES (%s,%s,%s,true)",
                    (tenant, f"q25-{slug}",
                     f"Q-25 Arrival College ({slug}, synthetic)"))
            if refused:
                with self.assertRaisesRegex(
                        psycopg.errors.RaiseException,
                        "already where you are putting it",
                        msg="a brand-new campus was SEATED OPEN and the "
                            "write landed — the fence already reads that "
                            "campus as open, so the row records an act "
                            "that never happened"):
                    set_freeze(self.conn, actor_ref=f"arrival-{slug}",
                               reason=f"probe: a campus row {slug}",
                               frozen=frozen, tenant_id=tenant)
                self.assertEqual(
                    self._q("SELECT count(*) FROM spine.tenant_send_freeze "
                            "WHERE tenant_id = %s", tenant)[0][0], 0,
                    "the refused arrival left a row behind")
            else:
                set_freeze(self.conn, actor_ref=f"arrival-{slug}",
                           reason=f"probe: a campus row {slug}",
                           frozen=frozen, tenant_id=tenant)
                # and the BEFORE seat still STAMPS on arrival: there is no
                # OLD to hold, so the row and its episode name the same
                # human because both were written from the same GUCs.
                self.assertEqual(
                    self._q("SELECT thrown_by, reason FROM "
                            "spine.tenant_send_freeze WHERE tenant_id = %s",
                            tenant)[0],
                    (f"arrival-{slug}", f"probe: a campus row {slug}"),
                    "the arriving row was not stamped with the named human")
            self.assertEqual(
                self._q("SELECT action FROM spine.send_freeze_episodes "
                        "WHERE tenant_id = %s", tenant), episodes,
                "the arrival test is not the fence's reading — a campus "
                "with no row is NOT FROZEN, so only a row arriving FROZEN "
                "moved anything")

    def test_the_campus_SWITCH_is_LIFTED_not_DELETED(self):
        """Q-25's ruling says the history is never DELETEd, and that was
        true of the LOG and false of the SWITCH: dropping the campus row
        lifted the freeze silently (the fence reads a missing row as NOT
        frozen) and took the thrower's name with it. THE FOURTH DOOR
        ADDED THE THIRD SPELLING: `SET tenant_id = <other>` is that same
        deletion wearing an UPDATE — the campus it governed reads NOT
        FROZEN again, and a campus that threw nothing acquires a freeze.
        No GUCs on the re-key probe on purpose: the re-key guard fires
        ahead of the naming one, so this refusal is its own."""
        self._seat(True, T, why="a row must exist for a DELETE to be "
                                "refused")
        for sql in (f"DELETE FROM spine.tenant_send_freeze WHERE tenant_id"
                    f" = '{T}'", "TRUNCATE spine.tenant_send_freeze",
                    "UPDATE spine.tenant_send_freeze SET tenant_id = "
                    f"'{OTHER_CAMPUS}' WHERE tenant_id = '{T}'"):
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

    def test_the_PLATFORM_SWITCH_is_LIFTED_not_DELETED(self):
        """THE FIFTH DOOR'S FINDING, and the root the four before it kept
        cornering. The campus switch got all three guards; the platform
        switch got a written excuse — deleting it fails CLOSED (a missing
        row reads FROZEN and every epoch read refuses), so it was left
        open. But the fourth door's arrival test READS that absence, and
        an absence anyone can manufacture is a fact anyone can fabricate:
        DELETE the ratified row and INSERT one saying `false`, and the
        log records an UNFREEZE that no human threw, signed with whatever
        name the writer declared. The absence is now unmanufacturable, so
        that sequence is refused AT THE DELETE — the first probe below IS
        the fabrication, stopped at its first statement."""
        value = ("SELECT value->>'frozen' FROM spine.send_policy WHERE "
                 "policy_key = 'global_send_freeze'")
        before = self._q(value)[0][0]
        for sql in ("DELETE FROM spine.send_policy WHERE policy_key = "
                    "'global_send_freeze'",
                    "TRUNCATE spine.send_policy",
                    # both directions, because a re-key is two things at
                    # once: the switch leaving its key, and some other
                    # ratified row arriving at it wearing its name.
                    "UPDATE spine.send_policy SET policy_key = "
                    f"'{OTHER_KEY}' WHERE policy_key = 'global_send_freeze'",
                    "UPDATE spine.send_policy SET policy_key = "
                    "'global_send_freeze' WHERE policy_key = 'quiet_hours'"):
            self._refused(psycopg.errors.RaiseException,
                          "an unfreeze is an UPDATE to false", sql)
        # and the replica-mode bypass, probed shut the day the guard lands
        # (the F-2 lesson: ENABLE ALWAYS). SET LOCAL, so the role dies
        # with the aborted transaction and no later witness inherits it.
        with self.assertRaisesRegex(psycopg.errors.RaiseException,
                                    "an unfreeze is an UPDATE to false"):
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("SET LOCAL session_replication_role = replica")
                cur.execute("DELETE FROM spine.send_policy WHERE "
                            "policy_key = 'global_send_freeze'")
        self.assertEqual(
            self._q("SELECT count(*), max(value->>'frozen') FROM "
                    "spine.send_policy WHERE policy_key = "
                    "'global_send_freeze'")[0], (1, before),
            "the platform switch's row moved under the refusals above — "
            "its absence is manufacturable again and the arrival test "
            "reads a fabrication")
        # the OTHER policy rows are ordinary ratified policy and stay
        # deletable: the guard names the switch, not the table. (Rolled
        # back, so the seeded ceiling is there for every other witness —
        # the same shape test_spend's probe uses.)
        with self.conn.transaction() as tx, self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.send_policy WHERE policy_key = "
                        "'ai_spend_ceiling'")
            deleted = cur.rowcount
            raise psycopg.Rollback(tx)
        self.assertEqual(deleted, 1,
                         "the delete guard widened past the switch — an "
                         "ordinary policy row is not the kill switch, and "
                         "this table is where both live")


if __name__ == "__main__":
    unittest.main()
