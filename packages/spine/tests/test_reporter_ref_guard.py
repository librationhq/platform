# A report keeps who reported it: the database refuses a change of
# `spine.reports.reporter_ref` in place, and every other lawful write to the
# row still passes. Migration: 0136_a_report_keeps_who_reported_it.sql.
#
# The ways this can fail, written before the migration:
#   F1 the runtime role rewrites the column, value to value (W1);
#   F2 the guard is written with `<>`, so a move to or from NULL slips by
#      (W2, W3);
#   F3 the same write arrives under another spelling: the upsert, or a
#      statement over two rows of which one changes (W4);
#   F4 the guard fires only in origin mode, so a superuser with no DDL turns
#      it off for the session; or the runtime role can turn it off (W5);
#   F5 the refusal prints the person it is protecting into a log (W6);
#   F6 the guard refuses more than this one column, and the shield's
#      re-evaluation, the shred or a report with no reporter stops working
#      (W7);
#   F7 the catalog says something other than the file: not ALWAYS, not a
#      plain row-level BEFORE UPDATE, no pinned search path (W8).
#
# A refusal is only read as this guard's refusal when it carries SQLSTATE
# 23514, this trigger as the constraint name and this function in its context.
# A control's own UPDATE only counts when it touched exactly one row. Every
# "as spine_app" leg proves the role and that row security still binds it.
#
# Fixtures are fictional-register only (@example.edu).
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402 — D-081.4: a missing dep FAILS loudly, never skips

from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.envelope import shred_envelope  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
GUARD = "a_reports_reporter_is_not_rewritten"
TRIGGER = "reports_reporter_ref_is_not_rewritten"
OLD = "alma.reporter@example.edu"
NEW = "ben.rewriter@example.edu"

_SET_REF = ("UPDATE spine.reports SET reporter_ref = %s "
            "WHERE tenant_id = %s AND report_id = %s")


class ReporterRefIsNotRewritten(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))

    def _app(self):
        """A connection as the runtime role, with both proofs read back."""
        c = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(c.close)
        c.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        c.execute("SET ROLE spine_app")
        self.assertEqual(c.execute("SELECT current_user").fetchone()[0],
                         "spine_app")
        self.assertIs(c.execute(
            "SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user"
        ).fetchone()[0], False)
        return c

    def _seed(self, reporter):
        """A real report through the real intake path, as the runtime role."""
        return intake_report(
            self._app(), tenant_id=T, source_channel="member_web",
            reporter_ref=reporter, verification_tier="unverified",
            content_text="A fictional leak in a fictional lab.",
            provenance={"source": "member_web", "chain": "direct"},
            intake_priority="normal")

    def _row(self, report, column="reporter_ref"):
        row = self.admin.execute(
            f"SELECT {column} FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s", (T, report)).fetchone()
        self.assertIsNotNone(row, "the row this witness reads is gone")
        return row[0]

    def _refused(self, conn, sql, args):
        """The statement must be refused by THIS guard, not merely refused."""
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            conn.execute(sql, args)
        e = caught.exception
        self.assertEqual(e.sqlstate, "23514")
        self.assertEqual(e.diag.constraint_name, TRIGGER)
        self.assertIn(f"spine.{GUARD}", e.diag.context or "")
        return e

    def _moved(self, conn, sql, args):
        """A control: exactly one row, or it witnessed nothing."""
        self.assertEqual(conn.execute(sql, args).rowcount, 1)

    # ── the refusals ────────────────────────────────────────────────────

    def test_W1_a_value_to_another_value_is_refused(self):
        report = self._seed(OLD)["report_id"]
        self._refused(self._app(), _SET_REF, (NEW, T, report))
        self.assertEqual(self._row(report), OLD)

    def test_W2_a_value_to_NULL_is_refused(self):
        report = self._seed(OLD)["report_id"]
        self._refused(self._app(), _SET_REF, (None, T, report))
        self.assertEqual(self._row(report), OLD)

    def test_W3_NULL_to_a_value_on_an_anonymous_report_is_refused(self):
        report = self._seed(None)["report_id"]
        self.assertIsNone(self._row(report))
        self._refused(self._app(), _SET_REF, (NEW, T, report))
        self.assertIsNone(self._row(report))

    def test_W4_the_upsert_is_refused(self):
        seeded = self._seed(OLD)
        self._refused(
            self._app(),
            "INSERT INTO spine.reports (report_id, tenant_id, card_id, "
            "source_channel, reporter_ref, verification_tier, content_text, "
            "provenance, intake_priority) VALUES (%s, %s, %s, 'member_web', "
            "%s, 'unverified', 'upsert', '{}', 'normal') "
            "ON CONFLICT (report_id) DO UPDATE "
            "SET reporter_ref = EXCLUDED.reporter_ref",
            (seeded["report_id"], T, seeded["card_id"], NEW))
        self.assertEqual(self._row(seeded["report_id"]), OLD)
        self.assertNotEqual(self._row(seeded["report_id"], "content_text"),
                            "upsert")

    def test_W4_a_statement_over_two_rows_one_changed_is_refused_whole(self):
        kept = self._seed(OLD)["report_id"]
        changed = self._seed(OLD)["report_id"]
        self._refused(
            self._app(),
            "UPDATE spine.reports SET shield_level = 'elevated', "
            "reporter_ref = CASE WHEN report_id = %s THEN %s "
            "ELSE reporter_ref END "
            "WHERE tenant_id = %s AND report_id = ANY(%s)",
            (changed, NEW, T, [kept, changed]))
        for report in (kept, changed):
            self.assertEqual(self._row(report), OLD)
            self.assertEqual(self._row(report, "shield_level"), "default")

    def test_W5_replica_mode_as_the_superuser_is_still_refused(self):
        report = self._seed(OLD)["report_id"]
        su = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(su.close)
        su.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        su.execute("SET session_replication_role = replica")
        self.assertEqual(su.execute("SELECT current_user").fetchone()[0],
                         "postgres")
        self.assertEqual(
            su.execute("SHOW session_replication_role").fetchone()[0],
            "replica")
        self._refused(su, _SET_REF, (NEW, T, report))
        self.assertEqual(self._row(report), OLD)

    def test_W5_the_runtime_role_cannot_turn_the_guard_off(self):
        report = self._seed(OLD)["report_id"]
        for sql, words in (
                ("SET session_replication_role = replica",
                 "permission denied to set parameter"),
                (f"ALTER TABLE spine.reports DISABLE TRIGGER {TRIGGER}",
                 "must be owner of table reports"),
                (f"DROP TRIGGER {TRIGGER} ON spine.reports",
                 "must be owner of relation reports")):
            with self.subTest(sql=sql):
                app = self._app()
                with self.assertRaises(
                        psycopg.errors.InsufficientPrivilege) as caught:
                    app.execute(sql)
                self.assertEqual(caught.exception.sqlstate, "42501")
                self.assertIn(words, caught.exception.diag.message_primary)
                # and the guard is still there, and still refuses
                self._refused(app, _SET_REF, (NEW, T, report))
        self.assertEqual(self._row(report), OLD)

    def test_W6_the_refusal_never_prints_the_person(self):
        with_ref = self._seed(OLD)["report_id"]
        anonymous = self._seed(None)["report_id"]
        for report, new in ((with_ref, NEW), (with_ref, None),
                            (anonymous, NEW)):
            with self.subTest(new=new, anonymous=report == anonymous):
                e = self._refused(self._app(), _SET_REF, (new, T, report))
                # Every field the server sent, not a list of the fields this
                # file thought of: a DETAIL or HINT added later is read too.
                said = [str(e)] + [
                    str(getattr(e.diag, name)) for name in dir(e.diag)
                    if not name.startswith("_")
                    and not callable(getattr(e.diag, name))
                    and getattr(e.diag, name) is not None]
                for field in said:
                    for person in (OLD, NEW, OLD.split("@")[0],
                                   NEW.split("@")[0]):
                        self.assertNotIn(person, field)
                # It still names what it refused: an empty message is not
                # the discretion this witness is asking for.
                self.assertIn("reporter_ref", e.diag.message_primary)
                self.assertIn(TRIGGER, e.diag.message_primary)

    def test_W9_a_change_of_case_alone_is_refused(self):
        # A reference seeded in one case and changed to the same reference
        # in another case is refused, lower to mixed and mixed to lower;
        # the seeded case is read back first, and after the refusal.
        for seed, new in ((OLD, "Alma.Reporter@example.edu"),
                          ("Alma.Reporter@example.edu", OLD)):
            with self.subTest(seed=seed, new=new):
                report = self._seed(seed)["report_id"]
                stored = self._row(report)
                self.assertEqual(stored, seed)
                self.assertNotEqual(new, stored)
                self.assertEqual(new.lower(), stored.lower())
                self._refused(self._app(), _SET_REF, (new, T, report))
                self.assertEqual(self._row(report), stored)

    def test_W10_a_change_of_surrounding_spaces_alone_is_refused(self):
        # The stored reference changed only by a leading space, or only by
        # a trailing space, is refused; the stored value is read back first,
        # without surrounding spaces, and after the refusal.
        for new in (" " + OLD, OLD + " "):
            with self.subTest(new=new):
                report = self._seed(OLD)["report_id"]
                stored = self._row(report)
                self.assertEqual(stored, OLD)
                self.assertEqual(stored, stored.strip())
                self.assertNotEqual(new, stored)
                self.assertEqual(new.strip(), stored)
                self._refused(self._app(), _SET_REF, (new, T, report))
                self.assertEqual(self._row(report), stored)

    def test_W11_a_change_of_unicode_normal_form_alone_is_refused(self):
        # The same reference written with a composed accented letter and
        # with the letter and its combining accent: either changed to the
        # other is refused; the seeded code points are read back first, and
        # after the refusal.
        composed = "chlo\u00e9.reporter@example.edu"
        decomposed = "chloe\u0301.reporter@example.edu"
        for seed, new in ((composed, decomposed), (decomposed, composed)):
            with self.subTest(seed=seed, new=new):
                report = self._seed(seed)["report_id"]
                stored = self._row(report)
                self.assertEqual(stored, seed)
                self.assertNotEqual(new, stored)
                self.assertEqual(new.replace("e\u0301", "\u00e9"),
                                 stored.replace("e\u0301", "\u00e9"))
                self._refused(self._app(), _SET_REF, (new, T, report))
                self.assertEqual(self._row(report), stored)

    def test_W12_a_change_of_dots_a_tag_or_inner_spaces_alone_is_refused(self):
        # The stored reference changed only by the dot before its `@` removed,
        # by a `+tag` added before the `@`, or by an inner space doubled, is
        # refused; the seeded value is read back first, and after the refusal.
        for seed, new, removed in (
                (OLD, "almareporter@example.edu", "."),
                (OLD, "alma.reporter+tag@example.edu", "+tag"),
                ("alma reporter@example.edu", "alma  reporter@example.edu",
                 " ")):
            with self.subTest(seed=seed, new=new):
                report = self._seed(seed)["report_id"]
                stored = self._row(report)
                self.assertEqual(stored, seed)
                self.assertNotEqual(new, stored)
                self.assertEqual(new.replace(removed, ""),
                                 stored.replace(removed, ""))
                self._refused(self._app(), _SET_REF, (new, T, report))
                self.assertEqual(self._row(report), stored)

    # ── the controls: lawful writes still pass ──────────────────────────

    def test_W7a_the_shield_level_moves_the_column_0006_names(self):
        report = self._seed(OLD)["report_id"]
        self._moved(self._app(),
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND report_id = %s", (T, report))
        self.assertEqual(self._row(report, "shield_level"), "elevated")
        self.assertEqual(self._row(report), OLD)

    def test_W7b_received_at_moves(self):
        report = self._seed(OLD)["report_id"]
        before = self._row(report, "received_at")
        self._moved(self._app(),
                    "UPDATE spine.reports SET received_at = received_at "
                    "- interval '2 hours' "
                    "WHERE tenant_id = %s AND report_id = %s", (T, report))
        self.assertLess(self._row(report, "received_at"), before)
        self.assertEqual(self._row(report), OLD)

    def test_W7c_the_real_shred_erases_and_the_reporter_stays(self):
        for reporter in (OLD, None):
            with self.subTest(reporter=reporter):
                seeded = self._seed(reporter)
                report, card = seeded["report_id"], seeded["card_id"]
                self.assertNotEqual(self._row(report, "content_text"), "")
                app = self._app()
                dek = app.execute(
                    "SELECT dek_id FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND card_id = %s", (T, card)
                ).fetchone()[0]
                shred_envelope(app, tenant_id=T, dek_id=dek)
                self.assertEqual(self._row(report, "content_text"), "")
                self.assertIsNotNone(self.admin.execute(
                    "SELECT shredded_at FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND dek_id = %s", (T, dek)
                ).fetchone()[0])
                self.assertEqual(self._row(report), reporter)

    def test_W7d_setting_the_column_to_itself_is_no_change(self):
        report = self._seed(OLD)["report_id"]
        self._moved(self._app(),
                    "UPDATE spine.reports SET reporter_ref = reporter_ref "
                    "WHERE tenant_id = %s AND report_id = %s", (T, report))
        self.assertEqual(self._row(report), OLD)

    def test_W7e_another_column_on_an_anonymous_report_moves(self):
        report = self._seed(None)["report_id"]
        self._moved(self._app(),
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND report_id = %s", (T, report))
        self.assertEqual(self._row(report, "shield_level"), "elevated")
        self.assertIsNone(self._row(report))

    # ── the catalog ─────────────────────────────────────────────────────

    def test_W8_the_catalog_says_what_the_file_says(self):
        row = self.admin.execute(
            "SELECT t.tgenabled::text, t.tgtype, t.tgattr::text, "
            "t.tgqual IS NULL, p.proconfig, p.prosecdef "
            "FROM pg_trigger t JOIN pg_proc p ON p.oid = t.tgfoid "
            "JOIN pg_namespace n ON n.oid = p.pronamespace "
            "WHERE t.tgrelid = 'spine.reports'::regclass "
            "AND t.tgname = %s AND p.proname = %s AND n.nspname = 'spine'",
            (TRIGGER, GUARD)).fetchone()
        self.assertIsNotNone(row, f"no trigger {TRIGGER} running spine.{GUARD}")
        enabled, tgtype, columns, no_when, config, definer = row
        self.assertEqual(enabled, "A")
        # pg_trigger.tgtype bits: 1 ROW, 2 BEFORE, 16 UPDATE, and nothing else.
        self.assertEqual(tgtype, 1 | 2 | 16)
        # A plain BEFORE UPDATE: `UPDATE OF <column>` or a WHEN clause would
        # narrow when it fires.
        self.assertEqual(columns, "")
        self.assertTrue(no_when)
        self.assertEqual(config, ["search_path=pg_catalog, pg_temp"])
        self.assertFalse(definer)

    # ── the refusal holds across the whole state, not just the seed ──────

    def test_W13_the_refusal_holds_at_every_channel_and_tier(self):
        # a guard that fires only for one source_channel or verification_tier
        channels = self.admin.execute(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
            "WHERE conrelid = 'spine.reports'::regclass "
            "AND conname = 'reports_source_channel_check'").fetchone()[0]
        channels = channels.split("'")[1::2]
        tiers = self.admin.execute(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
            "WHERE conrelid = 'spine.reports'::regclass "
            "AND conname = 'reports_verification_tier_check'").fetchone()[0]
        tiers = tiers.split("'")[1::2]
        # the tried values ARE the catalog's domains: a value added to either
        # CHECK later makes this row fail until it is tried here too.
        self.assertEqual(set(channels), {
            "member_web", "operator_console", "coordinator_relay",
            "campus_email", "outage_page", "perception_self_report",
            "member_sms"})
        self.assertEqual(set(tiers), {
            "authenticated_member", "operator", "coordinator_relay",
            "email_domain_verified", "unverified"})
        for channel in channels:
            with self.subTest(channel=channel):
                report = intake_report(
                    self._app(), tenant_id=T, source_channel=channel,
                    reporter_ref=OLD, verification_tier="unverified",
                    content_text="A fictional leak in a fictional lab.",
                    provenance={"source": channel, "chain": "direct"},
                    intake_priority="normal")["report_id"]
                self.assertEqual(self._row(report), OLD)
                self._refused(self._app(), _SET_REF, (NEW, T, report))
                self.assertEqual(self._row(report), OLD)
        for tier in tiers:
            with self.subTest(tier=tier):
                report = intake_report(
                    self._app(), tenant_id=T, source_channel="member_web",
                    reporter_ref=OLD, verification_tier=tier,
                    content_text="A fictional leak in a fictional lab.",
                    provenance={"source": "member_web", "chain": "direct"},
                    intake_priority="normal")["report_id"]
                self.assertEqual(self._row(report), OLD)
                self._refused(self._app(), _SET_REF, (NEW, T, report))
                self.assertEqual(self._row(report), OLD)

    def test_W14_the_refusal_holds_when_the_shield_is_elevated(self):
        # a guard that fires only at the default shield level
        report = self._seed(OLD)["report_id"]
        self._moved(self._app(),
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND report_id = %s", (T, report))
        self.assertEqual(self._row(report, "shield_level"), "elevated")
        self.assertEqual(self._row(report), OLD)
        self._refused(self._app(), _SET_REF, (NEW, T, report))
        self.assertEqual(self._row(report), OLD)

    def test_W15_a_change_of_the_domain_part_alone_is_refused(self):
        # a guard that folds the case of the domain part, or compares only
        # the local part; the local part is held fixed and only the domain
        # moves, by case and by a character.
        for new in ("alma.reporter@EXAMPLE.edu", "alma.reporter@example.org"):
            with self.subTest(new=new):
                report = self._seed(OLD)["report_id"]
                stored = self._row(report)
                self.assertEqual(stored, OLD)
                self.assertNotEqual(new, stored)
                self.assertEqual(new.split("@")[0], stored.split("@")[0])
                self.assertNotEqual(new.split("@")[1], stored.split("@")[1])
                self._refused(self._app(), _SET_REF, (new, T, report))
                self.assertEqual(self._row(report), stored)

    def test_W16_an_anonymous_report_to_the_empty_string_is_refused(self):
        # a guard that coalesces NULL and the empty string to one value
        report = self._seed(None)["report_id"]
        self.assertIsNone(self._row(report))
        self._refused(self._app(), _SET_REF, ("", T, report))
        self.assertIsNone(self._row(report))

    def test_W17_a_long_reference_changed_at_an_end_alone_is_refused(self):
        # a guard that compares only a left(k) or right(k) slice: a change at
        # the last character alone is invisible to left(k) for every k below
        # the length, and a change at the first character alone to right(k),
        # so these two kill the whole width family by that monotonicity.
        long_ref = "alma.reporter.lab@example.edu"
        self.assertEqual(len(long_ref), 29)
        last = long_ref[:-1] + ("x" if long_ref[-1] != "x" else "y")
        first = ("b" if long_ref[0] != "b" else "c") + long_ref[1:]
        for new in (last, first):
            with self.subTest(new=new):
                report = self._seed(long_ref)["report_id"]
                stored = self._row(report)
                self.assertEqual(stored, long_ref)
                self.assertNotEqual(new, stored)
                self.assertEqual(len(new), len(stored))
                self._refused(self._app(), _SET_REF, (new, T, report))
                self.assertEqual(self._row(report), stored)

    def test_W18_a_reporter_change_beside_another_column_is_refused(self):
        # a guard that fires only when nothing else moves in the same statement
        others = (
            ("received_at", "received_at = received_at - interval '2 hours'"),
            ("occurred_at", "occurred_at = now()"),
            ("content_text", "content_text = 'a fictional revision'"),
            ("verification_tier", "verification_tier = 'operator'"),
            ("intake_priority", "intake_priority = 'lep_low_confidence'"),
            ("provenance", "provenance = '{}'::jsonb"),
        )
        for column, clause in others:
            with self.subTest(column=column):
                report = self._seed(OLD)["report_id"]
                self.assertEqual(self._row(report), OLD)
                self._refused(
                    self._app(),
                    "UPDATE spine.reports SET reporter_ref = %s, " + clause +
                    " WHERE tenant_id = %s AND report_id = %s",
                    (NEW, T, report))
                self.assertEqual(self._row(report), OLD)

    def test_W19_the_refusal_holds_on_a_report_that_carries_occurred_at(self):
        # a guard conditioned on a nullable column being NULL (occurred_at)
        report = self._seed(OLD)["report_id"]
        self._moved(self._app(),
                    "UPDATE spine.reports SET occurred_at = now() "
                    "WHERE tenant_id = %s AND report_id = %s", (T, report))
        self.assertIsNotNone(self._row(report, "occurred_at"))
        self.assertEqual(self._row(report), OLD)
        self._refused(self._app(), _SET_REF, (NEW, T, report))
        self.assertEqual(self._row(report), OLD)

    def test_W20_the_superuser_in_origin_mode_is_also_refused(self):
        # a guard conditioned on the role or on origin replication mode alone
        report = self._seed(OLD)["report_id"]
        su = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(su.close)
        su.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        self.assertEqual(su.execute("SELECT current_user").fetchone()[0],
                         "postgres")
        self.assertEqual(
            su.execute("SHOW session_replication_role").fetchone()[0],
            "origin")
        self._refused(su, _SET_REF, (NEW, T, report))
        self.assertEqual(self._row(report), OLD)

    def test_W21_null_and_a_stored_reference_are_never_one_value(self):
        # a guard that coalesces NULL and a stored reference to one value, or
        # nullifies a stored reference: for each reference the fixtures use,
        # the anonymous report set to it, and it set to NULL, are both refused.
        refs = ("alma.reporter@example.edu", "ben.rewriter@example.edu",
                "Alma.Reporter@example.edu", "chloé.reporter@example.edu",
                "chloé.reporter@example.edu", "almareporter@example.edu",
                "alma.reporter+tag@example.edu", "alma reporter@example.edu")
        for ref in refs:
            with self.subTest(ref_to_null=ref):
                report = self._seed(ref)["report_id"]
                self.assertEqual(self._row(report), ref)
                self._refused(self._app(), _SET_REF, (None, T, report))
                self.assertEqual(self._row(report), ref)
            with self.subTest(anon_to_ref=ref):
                report = self._seed(None)["report_id"]
                self.assertIsNone(self._row(report))
                self._refused(self._app(), _SET_REF, (ref, T, report))
                self.assertIsNone(self._row(report))


if __name__ == "__main__":
    unittest.main()
