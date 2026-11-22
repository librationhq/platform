"""G-LS-2 / AC-1 · RULING 76'S OPENER ON AN ACCESSIBLE ENTRANCE, walked as one story.

**WHAT IS WALKED.** A member reports the Aspen west door opener by the web
form; the card goes from `POST /api/reports` to
`("resolved", "verified_resolved", "protect_complete")` by routes and beats
alone, on the seeded campus (`db/migrations/0032_the_synthetic_campus_graph.sql`:
`asset-opener-aspen-w` routed to `seat-doors-access` on `access.entrance`),
in a fresh tenant (the class's own database, no card before the story, and no
checkpoint for the tenant until the ending beat), and the route's export is
judged GREEN by the published verifier in its own process with the CA and
the head pinned. It is the story ledger row G-LS-2
(`exchange/CAPABILITY_LEDGER.md:154`) owes, and it walks the entrance-opener
half of AC-1's beta (`exchange/CAPABILITY_LEDGER.md:137`). The work order is
closed by the console's close route, never by a relayed poll, and the protect
axis is moved only by the notice's honest end.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (the living loop's rule, as
`test_journey_1_member_reports.py` keeps it): after the fixture this file
calls no organ. Every member act and every human act is an HTTP route; every
machine act is `worker.beat`; everything else is a read, but for leg (a)'s
positive controls (writes the database must refuse, a switch to READ WRITE,
and a `SET ROLE` the database must refuse) and the story's last assertion,
a write the database must refuse.

**THREE INSTRUMENTS, EACH WITHIN ITS REACH.**
- PostgreSQL's grants. `setUpClass` opens a superuser connection for the
  fixture and closes it before it returns; through it the fixture writes
  the rows and creates two login roles in the class's own database. The
  story reads as `ac1_story_reader`, which holds USAGE on schemas spine and
  graph and SELECT only on the seven ordinary story relations' needed
  columns: not a superuser, no
  RLS bypass, a member of no role. No session statement grants a privilege
  the role lacks, so each write the story sends on its connection (the
  lenders' included) fails for want of a grant. The health factory logs in as
  `ac1_story_health`, which can write `spine.provider_health` and no other
  table. Separate admitted spine_app machine and proof sockets and an
  admitted spine_fold socket keep protected reads and writes in their
  assigned roles. The machine reaches only `worker.beat`'s first argument;
  the fold reaches its fold argument. Leg (a) carries the belt's own witnesses: a write that matches no row,
  refused for want of privilege, and refused again after a switch to READ
  WRITE and a refused `SET ROLE postgres`; the catalog's word that the
  reader holds no write on any table and no use of any sequence in schemas
  spine, graph, console and intake_meta, and that the health role writes
  exactly one table there; and the health factory's own login, refused the
  same kind of write. The story's last assertions repeat the refused write
  and re-read the checkpoint rows.
- The chain, by its rows and by the beat's own report. In product code only
  `store/anchor.py` inserts into `spine.checkpoints`. The
  tenant's rows are asserted empty at leg (a) and just before the ending
  beat, exactly the four rows derived from the card's own seqs just after
  it, and the same rows after the stranger's export and at the story's
  end. Each beat's chain report (`worker.beat`'s `out["chain"]`) is asserted
  exactly: the first two beats anchor nothing, the ending beat anchors one
  card. So a re-anchor before the ending beat turns the story red whatever
  route it takes, and one after it adds a row that the later reads refuse.
- The tooth, an `ast` check over this file. The class's own methods are the
  only homes: a node at module level, in another class or in a module-level
  function has no home, and every clause that permits by home refuses it;
  a member name is bound once. Imports are a closed list, and every
  attribute on an imported name, or on a chain through one, is loaded
  (never assigned or deleted) and drawn from a closed list per name (the
  three lenders of `LivingLoop` among them). Dynamic lookup is refused: the built-ins that look a name up
  at run time (`getattr`, `setattr`, `delattr`, `vars`, `globals`,
  `locals`, `eval`, `exec`, `compile`, `__import__`, `breakpoint`),
  every dunder attribute, and every dunder name but `__file__`. The
  relayed-close and anchoring names are refused as identifiers. The
  attribute `machine` occurs at exactly three places (its admitted connect,
  its close, and `worker.beat`'s first argument). The separate `fold` and
  `proof` sockets have closed use sites; four direct `psycopg.connect`
  calls remain for fixture, reader, health, and fixture cleanup.

| leg | act | who |
|---|---|---|
| (a) belt, fresh | the positive controls (refused writes, a refused `SET ROLE`); the catalog witnesses; ordinary card read, protected checkpoint/event proof reads | the story's reader, health and admitted app proof connections |
| (b) report | `POST /api/reports` | the MEMBER |
| (b) understand, route, draft | **BEAT 1** (the stub mind, the fake wire) | the WORKER |
| (c) notice | `POST /api/console/notices/{id}/approve` | NAMED HUMAN |
| (c) send | **BEAT 2** (the fake wire) | the WORKER |
| (c) notice ends | `POST /api/console/notices/{id}/resolve` | NAMED HUMAN |
| (d) assign, acknowledge | `POST /api/console/cards/{id}/assign`, `POST /api/console/assignments/{id}/acknowledge` | NAMED HUMAN |
| (d) the console close | `POST /api/console/work-orders/{wo_id}/close` `{"cause": "done"}` | NAMED HUMAN |
| (e) clocks | `GET /api/console/stale`, `POST /api/console/stale/{task_id}/resolve` | NAMED HUMAN; the resolve seals no event on this card (measured), so this cell rests on the stale route's list emptying, not on a sealed act |
| (f) verification | `POST /api/console/cards/{id}/attest-verification` | NAMED HUMAN |
| (g) the ending | **BEAT 3** with the local test authority | the WORKER |
| (h) the stranger | `GET /api/console/cards/{id}/export`, `verifier/verify_libration_export.py` | named human, ANOTHER PROCESS |

**THE SEAMS.** Nothing in the product is patched; these are the arguments
and stand-ins this file hands the product:
- the stub mind, `worker.beat`'s `understanding` argument on the first beat
  only, with a fake prompt builder, the model name `stub-model` and the
  taxonomy release `issue-taxonomy/v0` (the worker's own assembly reads the
  release in force instead, `packages/spine/worker.py:2129`);
- the mind's fixed `"business_hours"` window;
- a `DbProviderHealth` the test builds over its own connection factory,
  which logs in as `ac1_story_health`;
- the beats' `window_at=None`;
- the fixed beat clock `now=living.NOW` (2026-08-12 14:00 UTC); the routes
  are handed no clock and run on the real one;
- the fake wire (`test_living_loop.FakeWire`);
- the local test authority (`openssl`) for the ending beat and the verifier;
- the in-process transport: every route is called through
  `fastapi.testclient.TestClient` over the app object, not over a socket;
- the two login roles the fixture creates in the class's own database,
  `ac1_story_reader` and `ac1_story_health`.

**WHAT THIS CANNOT DO.**
- The model is a stub: U1-U4 and U6-U8 are scripted answers, not an
  understanding pass. U5 is not even that: at these bytes the pipeline skips
  it before any dispatch for want of a recall producer
  (`packages/spine/understand/pipeline.py`, `STEPS_WITHOUT_AN_INPUT`).
- The wire is a fake, so nothing reaches a person.
- The clocks are split: the beats run at `living.NOW`, the routes at the
  real time.
- One audience member: the protect road with more than one recipient is not
  walked here.
- A stand-in reached through an object the story holds, rather than
  through a name this file imports, passes the tooth: the test client and
  its app, the stub mind and its health store, a value a route or a beat
  returns. The database refuses a write through such an object only on the
  reader's connection or, beyond `spine.provider_health`, on the health
  factory's. The routes connect with `SPINE_DATABASE_URL`, which the
  fixture sets to the admitted spine_app DSN; the app's write authority is
  separately narrowed by socket admission and database grants. Nor does the
  tooth confine what is done with a value an allowed
  attribute names: `os.environ` and `living.EP` can be changed in place,
  and `worker.beat` can be handed arguments other than its app and fold
  connections. Until the
  story's final assertion, any re-anchor, whatever path it takes,
  changes the checkpoint rows or
  the beat's chain report, and so fails the story. The cleanup
  runs after the final assertion and is not asserted.
- The verification is the seat's RECORDED WEAKENING, not the reporter's word.
  A web reporter cannot be asked at these bytes: `ride_back.askable` refuses
  any report that is not a matched text (`not_an_sms_report`,
  `packages/spine/ride_back.py:260-261`), and that module's docstring lists
  "ask a web reporter (ruling 137's web half)" among what it does not do
  (`packages/spine/ride_back.py:50`). So the attestation is accepted only as
  the weakening `reporter_ride_back` -> `operator_attestation` with a typed
  override reason (`packages/spine/verification.py`, `attest_verification`),
  and this file asserts that weakening from the verified chain. The
  reporter's ride-back on this report is NOT walked here; the texted
  ride-back is `test_verification.RideBack`'s. G-LS-1 states the law
  "Attestation is refused where the reporter can be asked"
  (`exchange/CAPABILITY_LEDGER.md:153`), so the expectation is that when
  ruling 137's web half lands this attestation is refused and this story
  must walk the ask.
- One scenario, once: AC-1's scenarios and repeated runs are not this file.
- The authority is the local test authority (`openssl`), not a real TSA.
"""
import ast
import os
import pathlib
import unittest
from datetime import timedelta

import psycopg

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests.app_role_fixture import (install_app_login,
                                                   install_fold_login)
from packages.spine.tests import test_living_loop as living
from packages.spine.understand.health_store import DbProviderHealth

T = db_util.TENANT
SEAT = "dean-rivera"
REPORTER = "wren@example.edu"
OPENER = "asset-opener-aspen-w"
DOORS = "seat-doors-access"
TEXT = "The Aspen west door opener will not open the door for a wheelchair."
#: One of 0005's six ratified reason codes (`spine.verification_params`,
#: kind 'reason'). Chosen because it is what is true here: the person this
#: leaf would ask, the web reporter, is someone the system has no way to
#: reach for the question at these bytes (no web ride-back exists).
#: The other five are false here:
#: - no_affected_person_identified: the reporter and the audience member are
#:   both identified;
#: - contact_would_create_safety_or_privacy_risk: nothing in this story makes
#:   contact risky; it is impossible, not dangerous;
#: - effect_requires_instrumented_or_regulated_test: the seat checks the
#:   opener by hand, with no instrument;
#: - pre_service_no_person_yet: the opener is in service, with a member on it;
#: - reporter_declined_and_no_sample_population: no one ever asks the
#:   reporter, so the reporter never declines.
REASON_CODE = "affected_people_unreachable"
#: The two login roles the fixture creates in the class's own database
#: (destroyed with it). The password is a test-only value, as `db_util.DSN`'s.
READER = "ac1_story_reader"
HEALTH = "ac1_story_health"
ROLE_PASSWORD = "test"
#: The four schemas the catalog witnesses read.
SCHEMAS = ("spine", "graph", "console", "intake_meta")
TENANT_SQL = "SELECT set_config('app.tenant_id',%s,false)"
FIXTURE_COUNTS = (
    "SELECT (SELECT count(*) FROM spine.memberships WHERE tenant_id = %s), "
    "(SELECT count(*) FROM spine.member_contacts WHERE tenant_id = %s)")
#: Each beat's chain report (`worker.beat`'s `out["chain"]`, the dict
#: `worker._seal` returns), measured at these bytes. Beats 1 and 2 pass no
#: signer, so they fold but anchor nothing; the ending beat's chain organ
#: anchors this one card (the terminal's own anchor is not in `out`).
CHAIN_BEAT_1 = {"sealed": 13, "quarantined": 0, "anchored": 0,
                "anchoring": "unconfigured"}
CHAIN_BEAT_2 = {"sealed": 8, "quarantined": 0, "anchored": 0,
                "anchoring": "unconfigured"}
CHAIN_BEAT_3 = {"sealed": 6, "quarantined": 0, "anchored": 1,
                "anchoring": "on", "tenant_anchored": 1}


class EntranceOpener(unittest.TestCase):
    """One fresh tenant, one card, one story."""

    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        # Cleanups run last-in first-out, so the database stops last, and a
        # `setUpClass` that raises after `start_db()` still runs them.
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(cls._restore, {k: os.environ.get(k) for k in (
            "SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")})
        app_dsn = install_app_login(cls)
        fold_dsn = install_fold_login(cls)
        os.environ["SPINE_DATABASE_URL"] = app_dsn
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        # THE FIXTURE: a superuser connection, opened and closed here and
        # never stored on the class. It creates the two roles and writes
        # the rows.
        # ponytail: the audience rows are copied from
        # `test_verification.RideBack.setUpClass`'s, cut to ONE person on
        # the seeded opener, so the assessment has exactly one recipient
        # and one notice is drafted; a shared fixture helper is the upgrade
        # if a third story needs it.
        story = living.NOW
        created_roles = []
        cls.addClassCleanup(cls._remove_story_roles, created_roles)
        with psycopg.connect(db_util.DSN, autocommit=True) as fx:
            for role in (READER, HEALTH):
                fx.execute("CREATE ROLE " + role + " LOGIN PASSWORD '"
                           + ROLE_PASSWORD + "' NOSUPERUSER NOBYPASSRLS "
                           "NOCREATEDB NOCREATEROLE NOREPLICATION")
                created_roles.append(role)
            fx.execute("GRANT USAGE ON SCHEMA spine, graph TO " + READER)
            # The story reader sees only ordinary story rows. Protected
            # chain/staging rows are read through the separately admitted
            # app proof socket below; 0142 forbids third-role ACLs there.
            for relation, columns in (
                    ("spine.memberships", "tenant_id"),
                    ("spine.member_contacts", "tenant_id"),
                    ("spine.cards", "tenant_id,card_id,base,resolve,protect"),
                    ("spine.notices", "tenant_id,card_id,notice_id,state"),
                    ("spine.audiences", "tenant_id,card_id,status"),
                    ("spine.work_orders", "tenant_id,card_id,wo_id"),
                    ("graph.releases", "tenant_id,release_id,ratified_at")):
                fx.execute(f"GRANT SELECT ({columns}) ON {relation} TO "
                           + READER)
            fx.execute("GRANT USAGE ON SCHEMA spine TO " + HEALTH)
            fx.execute("GRANT SELECT, INSERT, UPDATE ON spine.provider_health "
                       "TO " + HEALTH)
            fx.execute(TENANT_SQL, (T,))
            with fx.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'role',%s,'sis.roles',"
                    "%s,%s)",
                    (T, living.OKAFOR, OPENER,
                     story - timedelta(days=30),
                     story - timedelta(hours=1), story))
                for channel, endpoint in (("sms", living.EP[living.OKAFOR]),
                                          ("email", "okafor@example.edu")):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                        "%s,%s)",
                        (T, living.OKAFOR, channel, endpoint,
                         story - timedelta(hours=1), story))
            wrote = fx.execute(FIXTURE_COUNTS, (T, T)).fetchone()
        # THE STORY'S CONNECTION logs in as the reader; RLS binds it, so it
        # sets its own tenant (`set_config` is not a table write).
        cls.conn = psycopg.connect(db_util.DSN, user=READER,
                                   password=ROLE_PASSWORD, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute(TENANT_SQL, (T,))
        # Both production authorities are admitted as their actual direct
        # logins. The proof socket only reads protected rows; the reader
        # remains an independent no-write/no-protected-read login.
        cls.machine = worker._connect(app_dsn, T)
        cls.addClassCleanup(cls.machine.close)
        cls.fold = worker._connect_fold(fold_dsn, T)
        cls.addClassCleanup(cls.fold.close)
        cls.proof = worker._connect(app_dsn, T)
        cls.addClassCleanup(cls.proof.close)
        # VISIBILITY: the reader sees the rows the superuser wrote, so an
        # empty read later is the tenant's truth, not the reader's blindness.
        read = cls.conn.execute(FIXTURE_COUNTS, (T, T)).fetchone()
        if read != wrote or 0 in wrote:
            raise AssertionError(
                f"the story's reader does not see the fixture's rows: it "
                f"reads (memberships, contacts) {read}, the fixture wrote "
                f"{wrote}")

    @staticmethod
    def _restore(env):
        for k, v in env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @staticmethod
    def _remove_story_roles(created_roles):
        """Undo only fixture roles this class actually created, even on RED."""
        if not created_roles:
            return
        names = ", ".join(created_roles)  # fixed READER/HEALTH names only
        with db_util._admin() as admin:
            database_exists = admin.execute(
                "SELECT 1 FROM pg_database WHERE datname = 'postgres'"
            ).fetchone() is not None
            if database_exists:
                with psycopg.connect(db_util.DSN, autocommit=True) as fx:
                    fx.execute("DROP OWNED BY " + names)
            for role in reversed(created_roles):
                admin.execute("DROP ROLE " + role)

    # ── reads ────────────────────────────────────────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _tuple(self, card):
        return self._q("SELECT base, resolve, protect FROM spine.cards "
                       "WHERE tenant_id = %s AND card_id = %s", T, card)[0]

    def _release(self):
        return self._q("SELECT release_id FROM graph.releases "
                       "WHERE tenant_id = %s ORDER BY ratified_at DESC, "
                       "release_id DESC LIMIT 1", T)[0][0]

    def _checkpoints(self):
        return self._proof_q("SELECT seq_from, seq_to FROM spine.checkpoints "
                             "WHERE tenant_id = %s ORDER BY seq_to", T)

    def _proof_q(self, sql, *params):
        with self.proof.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _refused_write(self):
        with self.assertRaises(
                psycopg.errors.InsufficientPrivilege,
                msg="the story's connection can write: a zero-row DELETE "
                    "was not refused for want of privilege"):
            self.conn.execute("DELETE FROM spine.cards WHERE tenant_id = %s "
                              "AND false", (T,))

    def _mind(self, release):
        # ponytail: the stub mind's shape, copied from
        # `test_verification.RideBack._mind` and cut to the one card (no
        # per-card keying); a shared stub is the upgrade if more stories
        # walk the seeded campus.
        def call(step, prompt, on_progress):
            base = {"rationale": "because", "confidence": 0.9}
            return {
                "u1": {**base, "campus_relevant": True,
                       "emergency_like": False, "person_implicating": False},
                "u2": {**base, "leaf": "access.entrance"},
                "u3": {**base, "graph_release_ref": release,
                       "candidates": [{"entity_ref": OPENER, "rank": 1,
                                       "score": 0.95}]},
                "u4": {**base, "urgency": "elevated",
                       "safety_adjacent": False, "person_implicating": False},
                # No "u5": the pipeline skips it before any dispatch at
                # these bytes (`STEPS_WITHOUT_AN_INPUT`), so an answer here
                # would be dead code.
                "u6": {**base},
                "u7": {**base, "issue_description": "a door opener that "
                                                    "does not open"},
                "u8": {**base},
            }[step]

        return worker.Understanding(
            call=call,
            prompts_for=lambda conn, card_id, step, card_so_far, **_kw:
                f"prompt for {step} :: {card_id}",
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, user=HEALTH,
                                        password=ROLE_PASSWORD,
                                        autocommit=True)))

    def _beat(self, mind=None, sign=None, ca=None):
        wire = living.FakeWire()
        out = worker.beat(self.machine, fold_conn=self.fold, tenant_id=T, adapter=wire,
                          understanding=mind, sign=sign, trusted_ca_pem=ca,
                          window_at=None, now=living.NOW)
        return out, wire

    # ── THE STORY ────────────────────────────────────────────────────────
    def test_the_ENTRANCE_OPENER_is_REPORTED_by_WEB_and_ENDS_RESOLVED_by_ROUTES_and_BEATS_alone(  # noqa: E501
            self):
        # ── (a) THE BELT, then A FRESH TENANT: no card, no card-bearing
        # event, no checkpoint.
        # (i) The positive control: one write through the story's
        # connection. `AND false` matches no row, so it cannot change a row
        # even with the belt off; the database must refuse it for want of
        # privilege.
        self._refused_write()
        # (ii) A switch to READ WRITE is accepted and grants nothing; a bid
        # for the superuser's role is refused; the write is still refused.
        self.conn.execute(
            "SET SESSION CHARACTERISTICS AS TRANSACTION READ WRITE")
        with self.assertRaises(
                psycopg.errors.InsufficientPrivilege,
                msg="the story's connection took the superuser's role"):
            self.conn.execute("SET ROLE postgres")
        self._refused_write()
        # (iii) The catalog's word on both roles.
        self.assertEqual(
            self._q("SELECT session_user, current_user, rolsuper, "
                    "rolbypassrls FROM pg_roles WHERE rolname = "
                    "current_user"), [(READER, READER, False, False)],
            "the story's connection is not the plain reader role")
        self.assertEqual(
            self._q("SELECT count(*) FROM pg_auth_members m JOIN pg_roles r "
                    "ON r.oid = m.member WHERE r.rolname = current_user"),
            [(0,)], "the reader is a member of a role")
        tables = self._q(
            "SELECT n.nspname || '.' || c.relname, "
            "(has_any_column_privilege(current_user, c.oid, "
            "'INSERT,UPDATE') OR has_table_privilege(current_user, c.oid, "
            "'DELETE,TRUNCATE,TRIGGER,REFERENCES,MAINTAIN')), "
            "(has_any_column_privilege(%s, c.oid, 'INSERT,UPDATE') OR "
            "has_table_privilege(%s, c.oid, "
            "'DELETE,TRUNCATE,TRIGGER,REFERENCES,MAINTAIN')) "
            "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = ANY(%s) AND c.relkind IN ('r','p','v','m','f') "
            "ORDER BY 1", HEALTH, HEALTH, list(SCHEMAS))
        self.assertTrue(tables, "the catalog witness checked no table")
        self.assertEqual([t for t, w, _h in tables if w], [],
                         f"the reader can write a table (of {len(tables)} "
                         f"checked)")
        self.assertEqual([t for t, _w, h in tables if h],
                         ["spine.provider_health"],
                         f"the health role does not write exactly "
                         f"spine.provider_health (of {len(tables)} checked)")
        self.assertEqual(
            self._q("SELECT n.nspname || '.' || c.relname FROM pg_class c "
                    "JOIN pg_namespace n ON n.oid = c.relnamespace WHERE "
                    "n.nspname = ANY(%s) AND CASE WHEN c.relkind = 'S' "
                    "THEN has_sequence_privilege(current_user, c.oid, "
                    "'USAGE,SELECT,UPDATE') ELSE false END",
                    list(SCHEMAS)), [],
            "the reader can use or advance a sequence")
        for relation in ("event_staging", "events", "chain_state",
                         "card_merkle", "checkpoints"):
            with self.subTest(protected=relation):
                with self.assertRaises(
                        psycopg.errors.InsufficientPrivilege,
                        msg=f"the story reader can read protected "
                            f"spine.{relation}"):
                    self.conn.execute(
                        f"SELECT tenant_id FROM spine.{relation} LIMIT 1")
        self.assertEqual(self._checkpoints(), [],
                         "the tenant is not fresh: a checkpoint exists "
                         "before the story")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.cards WHERE tenant_id = %s",
                    T)[0][0], 0,
            "the tenant is not fresh: a card exists before the story")
        self.assertEqual(
            self._proof_q("SELECT count(*) FROM spine.events WHERE tenant_id = %s "
                    "AND card_id IS NOT NULL", T)[0][0], 0,
            "the tenant is not fresh: a card-bearing event exists before "
            "the story")
        release = self._release()
        mind = self._mind(release)
        # The health factory's own login: the health role, refused a write
        # on a story table.
        with mind.health._connect() as hc:
            self.assertEqual(
                hc.execute("SELECT session_user, current_user").fetchone(),
                (HEALTH, HEALTH),
                "the health factory does not log in as the health role")
            with self.assertRaises(
                    psycopg.errors.InsufficientPrivilege,
                    msg="the health factory's connection can write a story "
                        "table"):
                hc.execute("DELETE FROM spine.member_contacts WHERE "
                           "tenant_id = %s AND false", (T,))

        # ── (b) A MEMBER REPORTS BY WEB; BEAT 1 UNDERSTANDS, ROUTES, DRAFTS.
        r = self.client.post("/api/reports", json={
            "reporter_ref": REPORTER, "content_text": TEXT})
        self.assertEqual(r.status_code, 200,
                         f"the web report was refused: {r.text}")
        self.assertEqual(r.json()["disposition"], "admitted",
                         f"the web report was not admitted: {r.text}")
        card = r.json()["card_id"]
        out, _wire = self._beat(mind=mind)
        self.assertEqual(out["errors"], {},
                         f"the understanding beat refused: {out}")
        self.assertEqual(out["chain"], CHAIN_BEAT_1,
                         "the first beat's chain report is not the measured "
                         "one (it anchors nothing)")
        routes = self._proof_q(
            "SELECT payload FROM spine.events WHERE tenant_id = %s AND "
            "card_id = %s AND literal = 'route.resolved'", T, card)
        self.assertEqual(len(routes), 1, "not exactly one route.resolved "
                                         f"event on the card: {routes}")
        [(route,)] = routes
        self.assertEqual(
            (route.get("issue_class"), route.get("owner_ref")),
            ("access.entrance", DOORS),
            f"the card was not routed on access.entrance to {DOORS}: "
            f"{route}")
        drafts = self._q("SELECT notice_id::text, state FROM spine.notices "
                         "WHERE tenant_id = %s AND card_id = %s", T, card)
        self.assertEqual([s for _n, s in drafts], ["draft"],
                         f"not exactly one notice was drafted: {drafts}")
        notice = drafts[0][0]

        # ── (c) PROTECT BY THE PRODUCT: approve, send, the notice ends.
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the people who use this "
                                             "entrance must be told"})
        self.assertEqual(r.status_code, 200,
                         f"the seat's approval was refused: {r.text}")
        out, wire = self._beat()
        self.assertEqual(out["errors"], {}, f"the send beat refused: {out}")
        self.assertEqual(out["chain"], CHAIN_BEAT_2,
                         "the send beat's chain report is not the measured "
                         "one (it anchors nothing)")
        self.assertEqual(wire.sent, [living.EP[living.OKAFOR]],
                         "the send beat did not reach the one audience "
                         "member over the fake wire")
        self.assertNotEqual(self._tuple(card)[2], "protect_complete",
                            "the protect axis completed before the notice "
                            "ended")
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the opener works again and "
                                             "the notice is over"})
        self.assertEqual(r.status_code, 200,
                         f"the seat's notice resolve was refused: {r.text}")
        self.assertEqual(self._tuple(card)[2], "protect_complete",
                         "the protect axis was not moved by the notice's "
                         "honest end")
        self.assertEqual(
            {s for (s,) in self._q("SELECT status FROM spine.audiences "
                                   "WHERE tenant_id = %s AND card_id = %s",
                                   T, card)}, {"served"},
            "an audience row is not served after the notice ended")

        # ── (d) THE CONSOLE CLOSE: assign, acknowledge, close `done`.
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": SEAT, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200,
                         f"the assignment was refused: {r.text}")
        r = self.client.post(
            f"/api/console/assignments/{r.json()['assignment_id']}"
            "/acknowledge", json={})
        self.assertEqual(r.status_code, 200,
                         f"the acknowledgement was refused: {r.text}")
        self.assertNotEqual(self._tuple(card)[1], "work_done",
                            "the work was done before anyone closed it")
        wos = self._q("SELECT wo_id::text FROM spine.work_orders WHERE "
                      "tenant_id = %s AND card_id = %s", T, card)
        self.assertEqual(len(wos), 1, "not exactly one work order on the "
                                      f"card: {wos}")
        [(wo,)] = wos
        r = self.client.post(f"/api/console/work-orders/{wo}/close",
                             json={"cause": "done"})
        self.assertEqual(r.status_code, 200,
                         f"the console's close was refused: {r.text}")
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"),
                         "the console's close did not finish the work")

        # ── (e) THE CLOCKS: at least one open clock on the card, and every
        # one answered. Only non-empty is asserted, not which kinds open.
        answered = []
        for task in self.client.get("/api/console/stale").json()["tasks"]:
            if task["card_id"] == card:
                answered.append(task.get("kind"))
                r = self.client.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    json={"reason": "assigned and acknowledged at the seat"})
                self.assertEqual(r.status_code, 200,
                                 f"a clock's answer was refused: {r.text}")
        self.assertTrue(answered, "no open clock on the card was answered: "
                                  "leg (e) walked nothing")
        self.assertEqual(
            [t for t in self.client.get("/api/console/stale").json()["tasks"]
             if t["card_id"] == card], [],
            "an open clock remains on the card after every one was answered")

        # ── (f) THE WEAKENING: the seat attests; a web reporter cannot be
        # asked at these bytes, so it is accepted only as the recorded
        # weakening of the leaf's class.
        r = self.client.post(
            f"/api/console/cards/{card}/attest-verification",
            json={"reason_code": REASON_CODE,
                  "evidence": "the seat opened the Aspen west door with the "
                              "opener five times; it opens every time",
                  "override_reason": "a web reporter cannot be asked "
                                     "whether the fix held; the seat "
                                     "checked the opener by hand"})
        self.assertEqual(r.status_code, 200,
                         f"the seat's attestation was refused: {r.text}")
        self.assertEqual(self._tuple(card)[:2], ("active", "verified_resolved"),
                         "the attestation did not verify the work")
        self.assertEqual(
            [(p.get("override") or {}).get("old") for lit, p in self._proof_q(
                "SELECT literal, payload FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s ORDER BY created_at, "
                "staging_seq", T, card)
             if lit == "verification.class_selected"
             and p.get("class") == "operator_attestation"],
            ["reporter_ride_back"],
            "the attestation was not the recorded weakening of "
            "reporter_ride_back")

        # ── (g) THE ENDING: one beat with the local test authority.
        sign, ca, ca_path = self._authority()
        self.assertEqual(self._checkpoints(), [],
                         "the card was re-anchored before its ending")
        out, _wire = self._beat(sign=sign, ca=ca)
        self.assertEqual(out["errors"], {},
                         f"the ending beat refused: {out}")
        self.assertEqual(out["chain"], CHAIN_BEAT_3,
                         "the ending beat's chain report is not the measured "
                         "one (its chain organ anchors this one card)")
        self.assertEqual(out["terminal"]["sealing"]["sealed"], 1)
        self.assertEqual({k: v for k, v in out["terminal"].items()
                          if k != "sealing"},
                         {"resolved": 1, "returned": 0, "held": []},
                         "the ending beat did not resolve exactly this card")
        self.assertEqual(self._tuple(card),
                         ("resolved", "verified_resolved", "protect_complete"),
                         f"the ending beat did not resolve the card: {out}")
        # The ending beat writes four rows (measured), each starting at this
        # card's first event: the chain organ's two end at the event before
        # `card.proof_finalized`, and the terminal's two end at the card's
        # last event.
        ended = self._checkpoints()
        ev = self._proof_q("SELECT seq, literal FROM spine.events WHERE "
                     "tenant_id = %s AND card_id = %s ORDER BY seq", T, card)
        final = [i for i, (_s, lit) in enumerate(ev)
                 if lit == "card.proof_finalized"]
        self.assertEqual(len(final), 1, "not exactly one card.proof_finalized "
                                        f"event on the card: {ev}")
        self.assertEqual(
            ended, [(ev[0][0], ev[final[0] - 1][0])] * 2 + [(ev[0][0], ev[-1][0])] * 2,
            f"the ending's checkpoint rows are not the four derived from the "
            f"card's seqs (first event to the one before "
            f"card.proof_finalized twice, first event to the last twice): "
            f"checkpoints {ended}, card events {ev}")

        # ── (h) THE STRANGER: the route's export, GREEN in another process,
        # carries this card's story in order.
        events = [e for e in self._skeptic(card, ca_path,
                                          proof_conn=self.proof)
                  if e["card_id"] == card]
        self.assertEqual(self._checkpoints(), ended,
                         "a checkpoint was written after the ending")
        human = ("human", SEAT)
        steps = [
            ("report.received",
             lambda e: (e["actor_type"], e["actor_ref"])
             == ("human", REPORTER)),
            ("route.resolved", lambda e: True),
            ("notice.approved",
             lambda e: (e["actor_type"], e["actor_ref"]) == human),
            ("notice.resolved",
             lambda e: (e["actor_type"], e["actor_ref"]) == human),
            ("assign.assigned",
             lambda e: (e["actor_type"], e["actor_ref"]) == human),
            ("assign.acknowledged",
             lambda e: (e["actor_type"], e["actor_ref"]) == human),
            ("workorder.closed",
             lambda e: (e["actor_type"], e["actor_ref"]) == human
             and e["payload"].get("cause") == "done"),
            ("verification.class_selected",
             lambda e: (e["actor_type"], e["actor_ref"]) == human
             and e["payload"].get("class") == "operator_attestation"
             and (e["payload"].get("override") or {}).get("old")
             == "reporter_ride_back"),
            ("verification.confirmed",
             lambda e: (e["actor_type"], e["actor_ref"]) == human
             and e["payload"].get("reason_code") == REASON_CODE),
            ("card.proof_finalized",
             lambda e: (e["actor_type"], e["actor_ref"])
             == ("system_job", "worker.terminal")),
        ]
        self.assertEqual(events[0]["literal"], "report.received",
                         "the verified chain does not open this card with "
                         "its report")
        rest = events
        for literal, holds in steps:
            hits = [i for i, e in enumerate(rest)
                    if e["literal"] == literal and holds(e)]
            self.assertTrue(
                hits, f"the verified chain does not carry {literal!r} as "
                      f"this story's act AFTER the acts before it: "
                      f"{[(e['literal'], e['actor_type'], e['actor_ref']) for e in events]}")  # noqa: E501
            rest = rest[hits[0] + 1:]
        # The reader still holds no write when the story ends, and the
        # checkpoint rows are still the ending's.
        self._refused_write()
        self.assertEqual(self._checkpoints(), ended,
                         "a checkpoint was written after the ending")

    # ── THE TOOTH: what an `ast` check over this file confines ──────────
    def test_the_TOOTH_closed_imports_and_attributes_no_dynamic_lookup_no_relayed_close_or_anchoring_name_and_exact_socket_roles(  # noqa: E501
            self):
        # DB-free. It confines by node position inside the class's own
        # methods and by closed allow-lists; it reads no string constant.
        # No SQL-verb check and no switch check: the reader is refused a
        # write by privilege whatever its session says, the machine
        # connection reaches only `worker.beat`; four direct `connect`
        # sites and three admitted sockets are enumerated below.
        imports = {
            ("", "ast", None), ("", "os", None), ("", "pathlib", None),
            ("", "unittest", None), ("datetime", "timedelta", None),
            ("", "psycopg", None), ("packages.spine", "worker", None),
            ("packages.spine.tests", "db_util", None),
            ("packages.spine.tests", "test_living_loop", "living"),
            ("packages.spine.tests.app_role_fixture", "install_app_login",
             None),
            ("packages.spine.tests.app_role_fixture", "install_fold_login",
             None),
            ("packages.spine.understand.health_store", "DbProviderHealth",
             None),
            ("fastapi.testclient", "TestClient", None),
            ("packages.spine.api.app", "app", None)}
        allowed = {
            "ast": {"Assign", "AsyncFunctionDef", "Attribute", "Call",
                    "ClassDef", "Constant", "Expr", "FunctionDef", "Import",
                    "ImportFrom", "Lambda", "Load", "Name", "alias", "arg",
                    "iter_child_nodes", "keyword", "parse", "walk",
                    "withitem"},
            "os": {"environ"}, "os.environ": {"get", "pop"},
            "pathlib": {"Path"}, "unittest": {"TestCase", "expectedFailure"},
            "timedelta": set(), "psycopg": {"connect", "errors"},
            "psycopg.errors": {"InsufficientPrivilege"},
            "worker": {"beat", "Understanding", "_connect",
                       "_connect_fold"},
            "db_util": {"start_db", "stop_db", "DSN", "TENANT",
                        "_admin"},
            "living": {"LivingLoop", "FakeWire", "NOW", "OKAFOR", "EP"},
            "living.LivingLoop": {"_sign_in", "_authority", "_skeptic"},
            "DbProviderHealth": set(), "TestClient": set(), "app": set()}
        modules = {"ast", "os", "pathlib", "unittest", "psycopg", "worker",
                   "db_util", "living"}
        dynamic = {"getattr", "setattr", "delattr", "vars", "globals",
                   "locals", "eval", "exec", "compile", "__import__",
                   "breakpoint"}

        def dunder(s):
            return s.startswith("__") and s.endswith("__")

        def dotted(n):
            parts = []
            while isinstance(n, ast.Attribute):
                parts.insert(0, n.attr)
                n = n.value
            return ".".join([n.id, *parts]) if isinstance(n, ast.Name) else None

        tree = ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))
        up = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
        owner = [n for n in tree.body
                 if isinstance(n, ast.ClassDef) and n.name == "EntranceOpener"]
        self.assertEqual(len(owner), 1, "home: not exactly one EntranceOpener "
                                        "class in the module body")
        body = owner[0].body
        self.assertEqual(
            [s.lineno for s in body if not isinstance(
                s, (ast.Assign, ast.FunctionDef)) and not (
                isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))],
            [], "home: a class-body statement that is not a docstring, a "
                "plain binding or a method")
        bound = [s.name for s in body if isinstance(s, ast.FunctionDef)] + [
            t.id for s in body if isinstance(s, ast.Assign)
            for t in s.targets if isinstance(t, ast.Name)]
        self.assertEqual(sorted(bound), sorted(set(bound)),
                         f"home: a class member's name is bound twice: "
                         f"{sorted(bound)}")
        home = {n: m.name for m in body if isinstance(m, ast.FunctionDef)
                for n in ast.walk(m)}
        m_sites, c_sites, f_sites, p_sites, admitted_sites = [], [], [], [], []
        for n in ast.walk(tree):
            if not isinstance(n, (ast.Import, ast.ImportFrom, ast.Name,
                                  ast.Attribute, ast.keyword, ast.arg,
                                  ast.FunctionDef, ast.AsyncFunctionDef,
                                  ast.ClassDef, ast.alias)):
                continue
            fn, p, at = home.get(n), up.get(n), f"line {n.lineno}"
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                src = "" if isinstance(n, ast.Import) else (
                    "." * n.level + (n.module or ""))
                for a in n.names:
                    self.assertIn((src, a.name, a.asname), imports,
                                  f"imports: {src} {a.name} as {a.asname} is "
                                  f"outside the closed list at {at}")
            ids = ({n.id} if isinstance(n, ast.Name)
                   else {n.attr} if isinstance(n, ast.Attribute)
                   else {n.arg} if isinstance(n, (ast.keyword, ast.arg))
                   and n.arg
                   else {n.name} if isinstance(n, (ast.FunctionDef,
                                                   ast.AsyncFunctionDef,
                                                   ast.ClassDef))
                   else {n.asname, *n.name.split(".")} - {None}
                   if isinstance(n, ast.alias) else set())
            self.assertFalse(ids & {"record_poll", "checkpoint_card"},
                             f"names: a relayed close or an anchoring name "
                             f"is back at {at}: {ids}")
            self.assertFalse(ids & dynamic, f"dynamic lookup: {ids & dynamic} "
                                            f"at {at}")
            if isinstance(n, ast.Name):
                self.assertFalse(dunder(n.id) and n.id != "__file__",
                                 f"dynamic lookup: the dunder name {n.id} at "
                                 f"{at}")
                if n.id in modules:
                    self.assertTrue(
                        isinstance(p, ast.Attribute) and p.value is n
                        and isinstance(n.ctx, ast.Load),
                        f"aliases: the module name {n.id} is used other than "
                        f"as an attribute's base at {at}")
            if isinstance(n, ast.Attribute):
                self.assertFalse(dunder(n.attr), f"dynamic lookup: the dunder "
                                                 f"attribute {n.attr} at {at}")
                base = dotted(n.value)
                if base is not None and base.split(".")[0] in allowed:
                    self.assertIn(n.attr, allowed.get(base, set()),
                                  f"attributes: {base}.{n.attr} is outside "
                                  f"the closed list at {at}")
                    self.assertIsInstance(n.ctx, ast.Load,
                                          f"attributes: {base}.{n.attr} is "
                                          f"assigned or deleted at {at}")
            if isinstance(n, ast.Attribute) and n.attr == "machine":
                pp = up.get(p)
                site = None
                if dotted(n) not in ("cls.machine", "self.machine"):
                    pass
                elif (fn == "setUpClass" and isinstance(p, ast.Assign)
                      and p.targets == [n] and isinstance(p.value, ast.Call)
                      and dotted(p.value.func) == "worker._connect"):
                    site = "its connect"
                elif (fn == "setUpClass" and isinstance(p, ast.Attribute)
                      and p.attr == "close" and isinstance(pp, ast.Call)
                      and dotted(pp.func) == "cls.addClassCleanup"
                      and pp.args == [p]):
                    site = "its close in the cleanup"
                elif (fn == "_beat" and isinstance(p, ast.Call)
                      and dotted(p.func) == "worker.beat"
                      and p.args[:1] == [n]):
                    site = "worker.beat's first argument"
                self.assertIsNotNone(site, f"machine: the app connection "
                                           f"occurs outside its places "
                                           f"at {at}")
                m_sites.append(site)
            if isinstance(n, ast.Attribute) and n.attr in ("fold", "proof"):
                pp = up.get(p)
                site = None
                target = f"cls.{n.attr}"
                if (fn == "setUpClass" and isinstance(p, ast.Assign)
                        and p.targets == [n] and isinstance(p.value, ast.Call)
                        and dotted(n) == target
                        and dotted(p.value.func) ==
                        ("worker._connect_fold" if n.attr == "fold"
                         else "worker._connect")):
                    site = "its connect"
                elif (fn == "setUpClass" and isinstance(p, ast.Attribute)
                      and p.attr == "close" and isinstance(pp, ast.Call)
                      and dotted(pp.func) == "cls.addClassCleanup"
                      and pp.args == [p] and dotted(n) == target):
                    site = "its close in the cleanup"
                elif (fn == "_beat" and n.attr == "fold"
                      and dotted(n) == "self.fold"
                      and isinstance(p, ast.keyword)
                      and p.arg == "fold_conn" and p.value is n
                      and isinstance(pp, ast.Call)
                      and dotted(pp.func) == "worker.beat"):
                    site = "worker.beat's fold argument"
                elif (fn == "_proof_q" and n.attr == "proof"
                      and dotted(n) == "self.proof"
                      and isinstance(p, ast.Attribute)
                      and p.attr == "cursor"):
                    site = "proof query cursor"
                elif (fn == "test_the_ENTRANCE_OPENER_is_REPORTED_by_WEB_and_ENDS_RESOLVED_by_ROUTES_and_BEATS_alone"
                      and n.attr == "proof" and dotted(n) == "self.proof"
                      and isinstance(p, ast.keyword)
                      and p.arg == "proof_conn" and p.value is n):
                    site = "skeptic's proof argument"
                self.assertIsNotNone(site,
                                     f"{n.attr}: connection used outside "
                                     f"its reviewed places at {at}")
                (f_sites if n.attr == "fold" else p_sites).append(site)
            if (isinstance(n, ast.Attribute)
                    and dotted(n) in ("worker._connect",
                                      "worker._connect_fold")):
                host = up.get(p)
                site = None
                if (fn == "setUpClass" and isinstance(p, ast.Call)
                        and p.func is n and isinstance(host, ast.Assign)
                        and len(host.targets) == 1):
                    site = dotted(host.targets[0])
                self.assertIn(site, ("cls.machine", "cls.proof", "cls.fold"),
                              f"admission: unexpected socket at {at}")
                admitted_sites.append(site)
            if "connect" in ids:
                host = up.get(p)
                site = None
                if not (isinstance(n, ast.Attribute)
                        and dotted(n) == "psycopg.connect"
                        and isinstance(p, ast.Call) and p.func is n):
                    pass
                elif (fn == "setUpClass" and isinstance(host, ast.withitem)
                      and host.context_expr is p):
                    site = "the fixture's with"
                elif (fn == "setUpClass" and isinstance(host, ast.Assign)
                      and host.value is p):
                    site = {"cls.conn": "the reader's assignment"}.get(
                        dotted(host.targets[0])
                        if len(host.targets) == 1 else None)
                elif (fn == "_remove_story_roles"
                      and isinstance(host, ast.withitem)
                      and host.context_expr is p):
                    site = "owned-role cleanup's with"
                elif (isinstance(host, ast.Lambda) and host.body is p
                      and isinstance(up.get(host), ast.Call)
                      and dotted(up[host].func) == "DbProviderHealth"
                      and up[host].args == [host]):
                    site = "the health factory's lambda"
                self.assertIsNotNone(site, f"connect: a connection is opened "
                                           f"outside its reviewed places at {at}")
                c_sites.append(site)
        self.assertEqual(sorted(m_sites), sorted([
            "its connect", "its close in the cleanup",
            "worker.beat's first argument"]),
            "machine: the app connection escaped its reviewed places")
        self.assertEqual(sorted(f_sites), sorted([
            "its connect", "its close in the cleanup",
            "worker.beat's fold argument"]),
            "fold: the separate credential escaped its reviewed places")
        self.assertEqual(sorted(p_sites), sorted([
            "its connect", "its close in the cleanup",
            "proof query cursor", "skeptic's proof argument"]),
            "proof: the app read socket escaped its reviewed places")
        self.assertEqual(sorted(admitted_sites),
                         ["cls.fold", "cls.machine", "cls.proof"],
                         "admission: the app/fold/proof sockets changed")
        self.assertEqual(sorted(c_sites), sorted([
            "the fixture's with", "the reader's assignment",
            "the health factory's lambda", "owned-role cleanup's with"]),
            "connect: a connection is not opened exactly once at each of its "
            "four reviewed places")
