# MD-1 · MEMBER IDENTITY FACTS. RED-FIRST (maker 6600, stream C).
#
# The witnesses of investigator 6330's unit MD-1 (from its unit list), each
# written before its code and named against a failure mode:
#
#   W1 lifecycle derived wrongly          (sabotage: ignore `valid_to`)
#   W2 superseded or opted-out contact
#      treated as on file                 (sabotage: drop `superseded_at`)
#   W3 the V02 case rule broken           (sabotage: case-fold the local part)
#   W4 the one tenancy guard not called   (sabotage: delete the guard call)
#   W5 the binding table's fences         (sabotage: drop the index's WHERE)
#   W6 is_sensitive fails open            (sabotage: unknown kind -> False)
#   W7 the static acceptance              (sabotage: plant a writer line)
#
# MD-1 has no route. Its "end-to-end flow" is rows as main's writers
# produce them (E.164 sms endpoints, `app.py`'s supersede-then-insert),
# read back through the identity functions. The 12-cell AC-13 run is
# MD-8's; nothing here claims an AC-13 cell green.
#
# **NO SUPERUSER RLS WITNESS, BY DECISION** — test_memberships.py's reason:
# this suite connects as `postgres`, which bypasses RLS, so such a witness
# could not fail. The RLS proof for `spine.member_subjects` is
# test_rls_probe (live, as `spine_app`) and db-apply §3, whose derivations
# walk every RLS table the day it exists.
#
# psycopg is imported INSIDE the database class only, so the stdlib
# classes import on an interpreter without it.
import ast
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from packages.spine.member import identity  # noqa: E402

IDENTITY = REPO / "packages" / "spine" / "member" / "identity.py"

#: W7(a)'s writer shape: case-insensitive, any whitespace, the schema and
#: the table each optionally double-quoted. ponytail: INSERT only — an
#: UPDATE or COPY writer is not scanned; widen the pattern if one appears.
WRITER = re.compile(
    r'INSERT\s+INTO\s+"?spine"?\s*\.\s*"?member_subjects"?\b', re.I)
SCANNED = ("packages", "db", "tools", "scripts")
PRUNED_PARTS = {"node_modules", ".venv", "__pycache__", ".git"}


def _writers(roots):
    """Every (path, line) whose text carries WRITER, outside the tests."""
    hits = []
    for root in roots:
        for f in sorted(root.rglob("*")):
            if not f.is_file() or PRUNED_PARTS & set(f.parts):
                continue
            rel = f.relative_to(REPO).as_posix()
            if rel.startswith("packages/spine/tests/"):
                continue
            text = f.read_bytes().decode("utf-8", "replace")
            for n, line in enumerate(text.splitlines(), 1):
                if WRITER.search(line):
                    hits.append(f"{rel}:{n}")
    return hits


def _code_without_docstrings(src):
    """The module's code as the AST sees it: comments never enter, and
    every docstring is subtracted (the tenancy teeth's rule)."""
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef,
                             ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if (isinstance(first, ast.Expr)
                    and isinstance(first.value, ast.Constant)
                    and isinstance(first.value.value, str)):
                node.body = node.body[1:] or [ast.Pass()]
    return tree, ast.unparse(tree)


class NormalizeHandle(unittest.TestCase):
    """W3 (stdlib half): V02's case rule and the handle's shape."""

    def test_V02_the_LOCAL_PART_is_kept_byte_for_byte_the_DOMAIN_folds(self):
        self.assertEqual(identity.normalize_handle("Ann.Lee@EXAMPLE.EDU"),
                         "Ann.Lee@example.edu",
                         "V02: the domain is case-insensitive (RFC 5321 "
                         "§2.4) and folds; the local part may be "
                         "case-sensitive and is kept")
        self.assertEqual(identity.normalize_handle("  Ann.Lee@example.edu "),
                         "Ann.Lee@example.edu")
        self.assertNotEqual(identity.normalize_handle("Ann.Lee@example.edu"),
                            identity.normalize_handle("ann.lee@example.edu"),
                            "V02: two local parts that differ only in case "
                            "were made one handle — the local part was "
                            "case-folded")

    def test_every_PHONE_spelling_reaches_E164(self):
        for raw in ("+12025550143", "+1 202 555 0143", "(202) 555-0143",
                    "202.555.0143", "202-555-0143", "1-202-555-0143",
                    "2025550143", "12025550143"):
            with self.subTest(raw=raw):
                self.assertEqual(identity.normalize_handle(raw),
                                 "+12025550143")

    def test_MALFORMED_input_reads_None(self):
        for raw in (None, 42, b"+12025550143", "", "   ",
                    "a@b@example.edu", "@example.edu", "ann.lee@",
                    "Ann Lee@example.edu", "Ann.Lee@exam ple.edu",
                    "Ann.Lee\t@example.edu", "Ann\x00Lee@example.edu",
                    "Ann.Lee@exämple.edu",
                    "202-555-01AB", "+1202555O143", "555-0143",
                    "+1234567", "+1234567890123456", "+1 202\t555 0143"):
            with self.subTest(raw=raw):
                self.assertIsNone(identity.normalize_handle(raw))


class IsSensitive(unittest.TestCase):
    """W6: D-3 (DERIVED) fails closed — only an explicit marker that the
    audience read no declared dependency makes a record item non-sensitive
    (A17: sensitive coverage is never opened by a code by itself; it takes
    another proofing step)."""

    M = identity.AUDIENCE_READS_DECLARED

    def test_a_DECLARED_DEPENDENCY_is_sensitive(self):
        self.assertTrue(identity.is_sensitive({"kind": "declared_dependency"}))
        self.assertTrue(identity.is_sensitive(
            {"kind": "declared_dependency", self.M: False}),
            "a declared dependency IS the disability signal (0054:16); "
            "no marker can make it non-sensitive")

    def test_a_record_item_whose_AUDIENCE_READ_declarations_is_sensitive(self):
        for kind in ("notice", "delivery", "disposition"):
            with self.subTest(kind=kind):
                self.assertTrue(identity.is_sensitive({"kind": kind,
                                                       self.M: True}))

    def test_only_an_EXPLICIT_no_marker_makes_a_record_item_plain(self):
        for kind in ("notice", "delivery", "disposition"):
            with self.subTest(kind=kind):
                self.assertFalse(identity.is_sensitive({"kind": kind,
                                                        self.M: False}))

    def test_UNKNOWN_kind_MISSING_marker_or_non_mapping_FAIL_CLOSED(self):
        for item in ({"kind": "notice"}, {"kind": "delivery", self.M: None},
                     {"kind": "disposition", self.M: 0},
                     {"kind": "report", self.M: False}, {self.M: False},
                     {}, None, "notice", ["notice"]):
            with self.subTest(item=item):
                self.assertTrue(identity.is_sensitive(item),
                                "an item the rule cannot classify was "
                                "read as NOT sensitive — fail open")


class StaticAcceptance(unittest.TestCase):
    """W7: UNITS' static acceptance for MD-1, asked of the bytes."""

    def test_a_NO_INSERT_into_member_subjects_outside_the_tests(self):
        hits = _writers([REPO / d for d in SCANNED if (REPO / d).is_dir()])
        self.assertEqual(hits, [],
                         "a non-test writer of spine.member_subjects: the "
                         "binding provisions NOTHING (the 0099 / "
                         "`_resolve_by_subject` law)")

    def test_a_the_WRITER_pattern_BITES(self):
        """The scan is not vacuous: it finds this module's own fixture
        writer, and every spelling the scan claims to tolerate."""
        own = pathlib.Path(__file__).read_text()
        self.assertTrue(WRITER.search(own), "the fixture writer is missed")
        for s in ("insert into spine.member_subjects (",
                  'INSERT  INTO "spine"."member_subjects" (',
                  "Insert\n Into spine . member_subjects("):
            with self.subTest(s=s):
                self.assertTrue(WRITER.search(s))
        self.assertFalse(WRITER.search("INSERT INTO spine.member_subjects_x"))

    def test_b_identity_IMPORTS_nothing_from_OIDC(self):
        tree = ast.parse(IDENTITY.read_text())
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names += [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names += [f"{node.module or ''}.{a.name}" for a in node.names]
        self.assertTrue(names, "no import found: the walk sees nothing")
        self.assertEqual([n for n in names if "oidc" in n.lower()], [])

    def test_c_identity_never_NAMES_phone_matched_or_verification_tier(self):
        tree, code = _code_without_docstrings(IDENTITY.read_text())
        self.assertIn("assert_session_tenant", code, "the code is empty")
        for word in ("phone_matched", "verification_tier"):
            with self.subTest(word=word):
                self.assertNotIn(word, code,
                                 "rulings 144/145: the phone match is "
                                 "provenance only and opens no door; this "
                                 "module reads facts")


class IdentityFacts(unittest.TestCase):
    """W1, W2, W3 (database half), W4, W5 — against the worker's own
    Postgres, with fixture rows in the shapes main's writers produce."""

    @classmethod
    def setUpClass(cls):
        global psycopg
        import psycopg
        from packages.spine.tests import db_util
        cls.db_util = db_util
        cls.T1, cls.T2 = db_util.TENANT, "00000000-0000-4000-8000-000000000002"
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (cls.T1,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'cedar-hollow', 'Cedar Hollow College', true) "
                        "ON CONFLICT DO NOTHING", (cls.T2,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.db_util.stop_db()

    _seq = 0

    @classmethod
    def _phone(cls):
        """A fresh fictional E.164 endpoint (`+1NPA55501xx`), as the
        provider writes it (`app.py`'s sms intake)."""
        cls._seq += 1
        return f"+1202555{100 + cls._seq:04d}"

    def _ref(self, tag):
        return f"{tag}-{uuid.uuid4().hex[:8]}"

    def _contact(self, member, endpoint, *, tenant=None, opted_out=False,
                 source="sis.contacts"):
        channel = "email" if "@" in endpoint else "sms"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,%s,%s,%s,now(),now(),%s) RETURNING contact_id",
                (tenant or self.T1, member, channel, endpoint, source,
                 opted_out))
            return cur.fetchone()[0]

    def _supersede(self, member, endpoint, tenant=None):
        """`app.py`'s stop and reassignment: an UPDATE that sets only
        `superseded_at` (0070's trigger refuses any other column)."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.member_contacts SET superseded_at = "
                        "now() WHERE tenant_id = %s AND member_ref = %s AND "
                        "endpoint = %s AND superseded_at IS NULL",
                        (tenant or self.T1, member, endpoint))
            self.assertEqual(cur.rowcount, 1)

    def _membership(self, member, valid_from, valid_to=None, *, tenant=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, valid_to, source, as_of) "
                "VALUES (%s,%s,%s,'registration',%s,%s,'sis.registrar',"
                "now()) RETURNING membership_id",
                (tenant or self.T1, member, self._ref("course"), valid_from,
                 valid_to))
            return cur.fetchone()[0]

    def _bind(self, member, issuer, subject, *, tenant=None,
              bound_at=None, unbound_at=None):
        bound_at = bound_at or datetime.now(timezone.utc)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.member_subjects (tenant_id, member_ref, "
                "issuer, subject, bound_at, unbound_at) "
                "VALUES (%s,%s,%s,%s,%s,%s) RETURNING binding_id",
                (tenant or self.T1, member, issuer, subject, bound_at,
                 unbound_at))
            return cur.fetchone()[0]

    def _life(self, member):
        with self.conn.cursor() as cur:
            return identity.lifecycle(cur, self.T1, member)

    def _on_file(self, handle):
        with self.conn.cursor() as cur:
            return identity.contact_on_file(cur, self.T1, handle)

    # ── W1 lifecycle (D-5, DERIVED) ─────────────────────────────────────
    def test_W1_LIFECYCLE_is_derived_from_valid_to(self):
        now = datetime.now(timezone.utc)
        day = timedelta(days=1)
        open_, future_end, ended = (self._ref("m") for _ in range(3))
        self._membership(open_, now - 30 * day)
        self._membership(future_end, now - 30 * day, now + 30 * day)
        self._membership(ended, now - 60 * day, now - 30 * day)
        self._membership(ended, now - 20 * day, now - day)
        self.assertEqual(self._life(open_), "current")
        self.assertEqual(self._life(future_end), "current")
        self.assertEqual(self._life(ended), "departed",
                         "a member whose every row has ended read as "
                         "current — `valid_to` was not read")

        self.assertIsNone(self._life(self._ref("nobody")))
        starts_later = self._ref("m")
        self._membership(starts_later, now + 10 * day)
        self.assertIsNone(self._life(starts_later),
                          "a member whose only row starts in the future is "
                          "neither current nor departed")

        # a superseded open row does not make an ended member current
        revived = self._ref("m")
        self._membership(revived, now - 60 * day, now - 30 * day)
        stale = self._membership(revived, now - 10 * day)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.memberships SET superseded_at = now() "
                        "WHERE tenant_id = %s AND membership_id = %s",
                        (self.T1, stale))
        self.assertEqual(self._life(revived), "departed",
                         "a superseded belief was read as a live fact")

        # another campus's row for the same member_ref counts for nothing
        shared = self._ref("m")
        self._membership(shared, now - 30 * day, tenant=self.T2)
        self.assertIsNone(self._life(shared))
        self._membership(shared, now - 60 * day, now - 30 * day)
        self.assertEqual(self._life(shared), "departed")

    # ── W2 contact on file ──────────────────────────────────────────────
    def test_W2_only_a_LIVE_CONSENTING_contact_is_on_file(self):
        ep = self._phone()
        ann = self._ref("ann")
        cid = self._contact(ann, ep)
        self.assertEqual(self._on_file(ep), (ann, str(cid)))

        # V04's stale binding: the handle is recycled, supersede-then-insert
        recycled = self._phone()
        old, new = self._ref("old"), self._ref("new")
        self._contact(old, recycled)
        self._supersede(old, recycled)
        new_cid = self._contact(new, recycled, source="sis.reassignment")
        self.assertEqual(self._on_file(recycled), (new, str(new_cid)),
                         "V04: the recycled handle answered for its OLD "
                         "holder — the superseded row was read as live")

        gone = self._phone()
        self._contact(self._ref("m"), gone)
        self._supersede(self._last_member(gone), gone)
        self.assertIsNone(self._on_file(gone),
                          "a superseded-only endpoint read as on file")

        # a STOP: supersede-then-insert with opted_out (app.py's shape)
        stopped, member = self._phone(), self._ref("m")
        self._contact(member, stopped)
        self._supersede(member, stopped)
        self._contact(member, stopped, opted_out=True,
                      source="member_sms_stop")
        self.assertIsNone(self._on_file(stopped),
                          "an opted-out contact read as on file")

    def _last_member(self, endpoint):
        with self.conn.cursor() as cur:
            cur.execute("SELECT member_ref FROM spine.member_contacts WHERE "
                        "tenant_id = %s AND endpoint = %s AND superseded_at "
                        "IS NULL", (self.T1, endpoint))
            return cur.fetchone()[0]

    def test_W2_V01_two_members_on_one_endpoint_bind_NOBODY_in_either_order(self):
        for order in ("ab", "ba"):
            with self.subTest(order=order):
                ep, a, b = self._phone(), self._ref("a"), self._ref("b")
                for m in (a, b) if order == "ab" else (b, a):
                    self._contact(m, ep)
                self.assertIsNone(self._on_file(ep),
                                  "V01: an endpoint two members share bound "
                                  "one of them — by row order")

    def test_W2_another_CAMPUS_live_row_is_not_on_file(self):
        ep = self._phone()
        self._contact(self._ref("m"), ep, tenant=self.T2)
        self.assertIsNone(self._on_file(ep))

    # ── W3 V02 (database half) ──────────────────────────────────────────
    def test_W3_V02_the_stored_LOCAL_PART_must_match_exactly(self):
        lee = self._ref("lee")
        cid = self._contact(lee, "Ann.Lee@example.edu")
        self.assertEqual(self._on_file("Ann.Lee@EXAMPLE.EDU"),
                         (lee, str(cid)))
        self.assertIsNone(self._on_file("ann.lee@example.edu"),
                          "V02: a different local part (by case) found the "
                          "contact — the local part was case-folded")
        self.assertEqual(self._on_file(" (202) 555-0199 "), None)
        sms = self._ref("sms")
        sid = self._contact(sms, "+12025550198")
        self.assertEqual(self._on_file("(202) 555-0198"), (sms, str(sid)))

    # ── W4 the one guard ────────────────────────────────────────────────
    def test_W4_both_readers_REFUSE_a_session_that_is_not_the_tenant(self):
        with psycopg.connect(self.db_util.DSN, autocommit=True) as c:
            with c.cursor() as cur:
                for call in (lambda: identity.lifecycle(cur, self.T1, "m-1"),
                             lambda: identity.contact_on_file(
                                 cur, self.T1, "+12025550197")):
                    with self.subTest(session="unset"), \
                            self.assertRaisesRegex(ValueError, "app.tenant_id"):
                        call()
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.T2,))
                for call in (lambda: identity.lifecycle(cur, self.T1, "m-1"),
                             lambda: identity.contact_on_file(
                                 cur, self.T1, "+12025550197")):
                    with self.subTest(session="other"), \
                            self.assertRaisesRegex(ValueError,
                                                   "the session's tenant"):
                        call()

    # ── W5 the binding table ────────────────────────────────────────────
    ISS = "http://127.0.0.1:8080/libration-idp-simulator"

    def test_W5_ONE_LIVE_binding_per_campus_issuer_subject(self):
        sub = self._ref("sub")
        self._bind(self._ref("m"), self.ISS, sub)
        with self.assertRaises(psycopg.errors.UniqueViolation) as ctx:
            self._bind(self._ref("m"), self.ISS, sub)
        self.assertEqual(ctx.exception.diag.constraint_name,
                         "member_subjects_one_live_binding")

    def test_W5_an_UNBOUND_binding_and_a_new_LIVE_one_COEXIST(self):
        sub, now = self._ref("sub"), datetime.now(timezone.utc)
        self._bind(self._ref("old"), self.ISS, sub,
                   bound_at=now - timedelta(days=9),
                   unbound_at=now - timedelta(days=1))
        self._bind(self._ref("new"), self.ISS, sub)  # must not raise
        self._bind(self._ref("m"), self.ISS, sub, tenant=self.T2)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.member_subjects WHERE "
                        "tenant_id = %s AND subject = %s", (self.T1, sub))
            self.assertEqual(cur.fetchone()[0], 2)

    def test_W5_an_UNBINDING_before_its_BINDING_is_refused(self):
        now = datetime.now(timezone.utc)
        with self.assertRaises(psycopg.errors.CheckViolation) as ctx:
            self._bind(self._ref("m"), self.ISS, self._ref("sub"),
                       bound_at=now, unbound_at=now - timedelta(seconds=1))
        self.assertEqual(ctx.exception.diag.constraint_name,
                         "member_subjects_unbound_after_bound")


if __name__ == "__main__":
    unittest.main()
