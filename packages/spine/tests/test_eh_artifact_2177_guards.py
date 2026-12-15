"""Issue #2177: enforce actor binding, staging provenance, and per-literal
uniqueness for 0127's `emergency_handoff.artifact_ratified` and
`emergency_handoff.artifact_revoked` events on both `spine.event_staging`
and `spine.events`.

FAILURE MODES NAMED FIRST (kill table):
  1. Sealed-ledger actor forgery on `spine.events`: inserting an
     `artifact_ratified` or `artifact_revoked` event with `actor_type != 'human'`
     (e.g. `system_job`) or `actor_ref` != `a.ratified_by` / `r.revoked_by`,
     even under `spine_app` or `session_replication_role = replica`.
  2. Staging actor forgery / omission on `spine.event_staging`: staging an
     `artifact_ratified` or `artifact_revoked` row with missing `_actor`,
     machine `_actor`, or mismatched human handle.
  3. 1-row permanent `eh_artifact_proof` DoS: inserting a duplicate
     `artifact_ratified` or `artifact_revoked` row (exact copy or forged actor)
     for an already-ratified/revoked `artifact_id` or `request_id` into
     `spine.event_staging` or `spine.events`, turning `eh_artifact_proof(a)`
     to `'refused'` permanently.
  4. Unbacked / tampered artifact or revocation events: inserting an
     `artifact_ratified` for a nonexistent `artifact_id`, an `artifact_revoked`
     for an unrevoked `artifact_id`, a non-NULL `card_id`, missing `scope`, or
     tampered payload.
  5. Over-strict regression breaking `probe_0127_governed_handoff` or artifact
     replacement (where replacement ratification and auto-revocation lawfully
     share one `request_id` across the two literals).

All data is fictional (`example.edu`, `555-01xx`, `dean-rivera`).
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import tomllib
import unittest
from uuid import uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO / "db" / "migrations"
STEM = "eh_artifact_guards"


def _find_migration() -> tuple[pathlib.Path, pathlib.Path]:
    matches = sorted(MIGRATIONS_DIR.glob(f"[0-9][0-9][0-9][0-9]_{STEM}.sql"))
    if len(matches) != 1:
        raise AssertionError(
            f"expected exactly one *_{STEM}.sql migration, found: "
            f"{[p.name for p in matches]}"
        )
    sql_path = matches[0]
    ledger_path = sql_path.with_suffix(".ledger.toml")
    return sql_path, ledger_path


class EhArtifact2177StaticContractTest(unittest.TestCase):
    """Zero-DB contract tests pinning 0161's SQL, ledger, and floor invariants."""

    def test_migration_and_sibling_ledger_exist_and_self_record(self):
        sql_path, ledger_path = _find_migration()
        self.assertTrue(ledger_path.is_file(), f"missing sibling ledger {ledger_path.name}")
        version = sql_path.name.split("_")[0]
        sql = sql_path.read_text(encoding="utf-8")
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn(f"'{version}'", sql)

        ledger_text = ledger_path.read_text(encoding="utf-8")
        data = tomllib.loads(ledger_text)
        self.assertEqual(data.get("weakenings"), [])
        self.assertEqual(data.get("always_triggers"), 2)
        self.assertEqual(data.get("enable_rls"), 0)
        self.assertNotIn("named=", ledger_text)

    def test_functions_are_security_invoker_pinned_search_path_and_enable_always(self):
        sql_path, _ = _find_migration()
        raw = sql_path.read_text(encoding="utf-8")
        stripped = strip_comments(raw)

        self.assertNotRegex(stripped, re.compile(r"SECURITY\s+DEFINER", re.I))
        for fn in ("spine.eh_artifact_staging_guard", "spine.eh_artifact_event_guard"):
            pat = re.compile(
                rf"CREATE\s+FUNCTION\s+{re.escape(fn)}\s*\(\).*?"
                rf"SECURITY\s+INVOKER.*?SET\s+search_path\s*=\s*pg_catalog\s*,\s*spine\s*,\s*pg_temp",
                re.I | re.S,
            )
            self.assertRegex(
                stripped, pat,
                f"{fn} must be SECURITY INVOKER with SET search_path = pg_catalog, spine, pg_temp",
            )

        from packages.spine.tests import test_schema_immutability as si
        always = {(t.lower(), g.lower()) for t, g in si._ENABLE_ALWAYS.findall(stripped)}
        self.assertEqual(
            always,
            {
                ("spine.event_staging", "zz_eh_artifact_staging_guard"),
                ("spine.events", "eh_artifact_event_guard"),
            },
        )

    def test_per_literal_partial_unique_indexes_declared_on_staging_and_events(self):
        sql_path, _ = _find_migration()
        stripped = strip_comments(sql_path.read_text(encoding="utf-8"))
        for idx in (
            "eh_staging_artifact_ratified_once",
            "eh_staging_artifact_ratified_request_once",
            "eh_staging_artifact_revoked_once",
            "eh_staging_artifact_revoked_request_once",
            "eh_events_artifact_ratified_once",
            "eh_events_artifact_ratified_request_once",
            "eh_events_artifact_revoked_once",
            "eh_events_artifact_revoked_request_once",
        ):
            self.assertRegex(
                stripped,
                re.compile(rf"CREATE\s+UNIQUE\s+INDEX\s+{idx}\b", re.I),
                f"missing partial unique index {idx}",
            )

    def test_zero_floor_collisions_no_human_literal_no_episode_guard_no_weakenings(self):
        sql_path, _ = _find_migration()
        raw = sql_path.read_text(encoding="utf-8")
        stripped = strip_comments(raw)

        # Must not trip test_ledger_withholds_member_contact.SQL_HUMAN_ACTOR_SITES
        self.assertIsNone(
            re.search(r"""(?<!')'human'(?!')|"human\"""", raw),
            "0161 must derive actor type from a.ratification_proof without literal 'human'",
        )
        self.assertIsNone(
            re.search(r"INSERT\s+INTO\s+spine\s*\.\s*(?:event_staging|events)\b", raw, re.I),
            "0161 must not contain staging/events INSERT text",
        )
        # Must not redefine spine.eh_episode_guard (TheRestatedGuard exact 2-hit pin)
        self.assertIsNone(
            re.search(r"CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+spine\.eh_episode_guard\s*\(", raw, re.I),
        )
        # Must carry zero L6 weakening spellings
        from packages.spine.tests import test_migrations as tm
        self.assertEqual(tm._WEAKENING.findall(stripped), [])
        # Payload comparisons must use ::pg_catalog.text (0131 pattern, hardened
        # against pg_temp.text shadowing) so JSONB numeric respellings (1.0 vs 1)
        # cannot slip past semantic equality or be hijacked by pg_temp casts.
        self.assertEqual(
            stripped.count("NEW.payload::pg_catalog.text IS DISTINCT FROM"),
            4,
            "all four NEW.payload comparisons in 0161 must compare ::pg_catalog.text",
        )
        self.assertIn(
            "s.payload::pg_catalog.text IS NOT DISTINCT FROM expected_staged::pg_catalog.text",
            stripped,
        )
        self.assertEqual(stripped.count("::pg_catalog.uuid"), 2)
        self.assertEqual(stripped.count("OPERATOR(pg_catalog.~)"), 2)
        self.assertNotIn("::text", stripped)
        self.assertNotIn("::uuid", stripped)


class EhArtifact2177LiveGuardTest(unittest.TestCase):
    """Live PG18 behavioral tests under restricted `spine_app` role."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def setUp(self):
        import psycopg
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))

        row = self.conn.execute(
            "SELECT operator_id, handle, display_name FROM spine.operators "
            "WHERE tenant_id = %s AND handle = 'dean-rivera' AND active",
            (db_util.TENANT,),
        ).fetchone()
        self.assertIsNotNone(row, "seed active operator dean-rivera must exist")
        from packages.spine.api.session import WitnessedOperator
        self.operator = WitnessedOperator(
            operator_id=str(row[0]),
            handle=row[1],
            display_name=row[2],
            tenant_id=db_util.TENANT,
            campus="meridian",
        )

    def _artifact_body(self, replaces_artifact_id=None, mode="fake_auto"):
        if replaces_artifact_id is None:
            head = self.conn.execute(
                "SELECT artifact_id FROM spine.emergency_handoff_heads WHERE tenant_id = %s",
                (db_util.TENANT,),
            ).fetchone()
            replaces_artifact_id = str(head[0]) if head else None
        return {
            "request_id": str(uuid4()),
            "replaces_artifact_id": replaces_artifact_id,
            "reason": "Fictional #2177 artifact guard exercise.",
            "owner_handle": "dean-rivera",
            "contacts": [{"contact_ref": "fictional-guard-desk", "endpoint": "555-0142"}],
            "template_id": "fictional_referral_v1",
            "mode": mode,
        }

    def _ratify(self):
        from packages.spine.triage.handoff import ratify_artifact
        status, made = ratify_artifact(
            self.conn,
            tenant_id=db_util.TENANT,
            operator=self.operator,
            body=self._artifact_body(),
        )
        self.assertEqual(status, 201)
        return made

    def _revoke(self, artifact_id):
        from packages.spine.triage.handoff import revoke_artifact
        return revoke_artifact(
            self.conn,
            tenant_id=db_util.TENANT,
            operator=self.operator,
            artifact_id=artifact_id,
            body={"request_id": str(uuid4()), "reason": "Fictional #2177 revocation exercise."},
        )

    def _fold(self):
        from packages.spine.store.fold import fold_staging
        return fold_staging(self.conn, tenant_id=db_util.TENANT)

    def _proof_status_db(self, artifact_id):
        return self.conn.execute(
            "SELECT spine.eh_artifact_proof(a) FROM spine.emergency_handoff_artifacts a "
            "WHERE tenant_id = %s AND artifact_id = %s",
            (db_util.TENANT, artifact_id),
        ).fetchone()[0]

    def _next_synthetic_seq(self):
        cur_max = self.conn.execute(
            "SELECT coalesce(max(seq), 0) FROM spine.events WHERE tenant_id = %s",
            (db_util.TENANT,),
        ).fetchone()[0]
        return max(int(cur_max) + 1000, 217700)

    def _assert_refused_as_app(self, sql, params, *, exc_type, constraint):
        with self.assertRaises(exc_type) as caught:
            with self.conn.transaction():
                self.conn.execute("SET LOCAL ROLE spine_app")
                self.conn.execute(sql, params)
                self.conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
        self.assertEqual(caught.exception.diag.constraint_name, constraint)

    def test_legitimate_ratify_replace_revoke_fold_and_load_authority_succeeds(self):
        from packages.spine.triage.handoff import load_authority

        first = self._ratify()
        self.assertEqual(self._proof_status_db(first["artifact_id"]), "pending")
        self._fold()
        self.assertEqual(self._proof_status_db(first["artifact_id"]), "sealed")
        auth1 = load_authority(
            self.conn, tenant_id=db_util.TENANT, artifact_id=first["artifact_id"]
        )
        self.assertEqual(auth1.artifact_id, first["artifact_id"])

        # Replacing first auto-revokes first using the SAME request_id across
        # artifact_ratified (second) and artifact_revoked (first). Per-literal
        # unique indexes must admit both without colliding.
        second = self._ratify()
        self.assertEqual(second["replaces_artifact_id"], first["artifact_id"])
        self._fold()
        self.assertEqual(self._proof_status_db(second["artifact_id"]), "sealed")
        auth2 = load_authority(
            self.conn, tenant_id=db_util.TENANT, artifact_id=second["artifact_id"]
        )
        self.assertEqual(auth2.artifact_id, second["artifact_id"])

        rev_count = self.conn.execute(
            "SELECT count(*) FROM spine.events WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_revoked' "
            "AND payload->>'artifact_id' = %s AND actor_type = 'human' "
            "AND actor_ref = 'dean-rivera'",
            (db_util.TENANT, first["artifact_id"]),
        ).fetchone()[0]
        self.assertEqual(rev_count, 1)

        # Explicit revocation of second also stages and folds cleanly.
        self._revoke(second["artifact_id"])
        self._fold()
        rev2_count = self.conn.execute(
            "SELECT count(*) FROM spine.events WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_revoked' "
            "AND payload->>'artifact_id' = %s AND actor_type = 'human' "
            "AND actor_ref = 'dean-rivera'",
            (db_util.TENANT, second["artifact_id"]),
        ).fetchone()[0]
        self.assertEqual(rev2_count, 1)

    def test_forged_actor_type_actor_ref_and_probe_0127_flow_on_events_under_spine_app(self):
        import psycopg

        # Drain any prior staged rows first so only this artifact is unfolded.
        self._fold()
        made = self._ratify()
        aid = made["artifact_id"]
        self._revoke(aid)

        ratified_staged = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_ratified' "
            "AND payload->>'artifact_id' = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]
        revoked_staged = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_revoked' "
            "AND payload->>'artifact_id' = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]

        card_id = str(
            self.conn.execute(
                "INSERT INTO spine.cards(tenant_id, overlay) VALUES (%s, 'engaged') "
                "RETURNING card_id",
                (db_util.TENANT,),
            ).fetchone()[0]
        )

        insert_event = (
            "INSERT INTO spine.events("
            "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
            "canonical_bytes, row_hash) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, decode('00','hex'), decode('00','hex'))"
        )
        seq = self._next_synthetic_seq()

        for offset, (literal, staged) in enumerate([
            ("emergency_handoff.artifact_ratified", ratified_staged),
            ("emergency_handoff.artifact_revoked", revoked_staged),
        ]):
            body = {k: v for k, v in staged.items() if k != "_actor"}

            # 1. Legitimate direct insert (mirrors probe_0127_governed_handoff) succeeds inside rollback.
            class _Rollback(Exception):
                pass

            try:
                with self.conn.transaction():
                    self.conn.execute("SET LOCAL ROLE spine_app")
                    self.conn.execute(
                        insert_event,
                        (db_util.TENANT, seq + offset, None, literal, "human", "dean-rivera", json.dumps(body)),
                    )
                    self.conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
                    cnt = self.conn.execute(
                        "SELECT count(*) FROM spine.events WHERE tenant_id = %s AND seq = %s",
                        (db_util.TENANT, seq + offset),
                    ).fetchone()[0]
                    self.assertEqual(cnt, 1)
                    raise _Rollback
            except _Rollback:
                pass

            # 2. Forged actor_type (system_job) -> refused by eh_artifact_event_guard.
            self._assert_refused_as_app(
                insert_event,
                (db_util.TENANT, seq + offset, None, literal, "system_job", "dean-rivera", json.dumps(body)),
                exc_type=psycopg.errors.CheckViolation,
                constraint="eh_artifact_event_guard",
            )

            # 3. Forged actor_ref (different human handle) -> refused by eh_artifact_event_guard.
            self._assert_refused_as_app(
                insert_event,
                (db_util.TENANT, seq + offset, None, literal, "human", "forged-other-seat", json.dumps(body)),
                exc_type=psycopg.errors.CheckViolation,
                constraint="eh_artifact_event_guard",
            )

            # 4. probe_0127_governed_handoff negative constraints keep their exact names.
            self._assert_refused_as_app(
                insert_event,
                (
                    db_util.TENANT,
                    seq + offset,
                    None,
                    literal,
                    "human",
                    "dean-rivera",
                    json.dumps({k: v for k, v in body.items() if k != "scope"}),
                ),
                exc_type=psycopg.errors.CheckViolation,
                constraint="card_scope",
            )
            self._assert_refused_as_app(
                insert_event,
                (
                    db_util.TENANT,
                    seq + offset,
                    None,
                    literal,
                    "human",
                    "dean-rivera",
                    json.dumps({**body, "scope": "system"}),
                ),
                exc_type=psycopg.errors.CheckViolation,
                constraint="eh_artifact_event_shape",
            )
            self._assert_refused_as_app(
                insert_event,
                (db_util.TENANT, seq + offset, card_id, literal, "human", "dean-rivera", json.dumps(body)),
                exc_type=psycopg.errors.CheckViolation,
                constraint="eh_artifact_event_shape",
            )

    def test_unbacked_and_unrevoked_artifact_ids_refused_on_staging_and_events(self):
        import psycopg

        made = self._ratify()
        aid = made["artifact_id"]
        staged_rat = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_ratified' "
            "AND payload->>'artifact_id' = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]

        fake_aid = str(uuid4())
        fake_rat = {**staged_rat, "artifact_id": fake_aid, "request_id": str(uuid4())}
        fake_rev = {
            "schema": "emergency-handoff/v1",
            "scope": "tenant",
            "simulation": True,
            "artifact_id": aid,  # exists, but NOT revoked!
            "request_id": str(uuid4()),
            "artifact_sha256": made["artifact_sha256"],
            "replacement_artifact_id": None,
            "revoked_at": "2026-12-06T00:00:00.000000Z",
            "reason": "Fictional unrevoked forgery.",
            "_actor": {"type": "human", "ref": "dean-rivera"},
        }

        stage_sql = (
            "INSERT INTO spine.event_staging(tenant_id, card_id, literal, payload) "
            "VALUES (%s, NULL, %s, %s::jsonb)"
        )
        event_sql = (
            "INSERT INTO spine.events("
            "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
            "canonical_bytes, row_hash) "
            "VALUES (%s, %s, NULL, %s, 'human', 'dean-rivera', %s::jsonb, "
            "decode('00','hex'), decode('00','hex'))"
        )
        seq = self._next_synthetic_seq()

        for literal, payload in [
            ("emergency_handoff.artifact_ratified", fake_rat),
            ("emergency_handoff.artifact_revoked", fake_rev),
        ]:
            self._assert_refused_as_app(
                stage_sql,
                (db_util.TENANT, literal, json.dumps(payload)),
                exc_type=psycopg.errors.CheckViolation,
                constraint="eh_artifact_event_shape",
            )
            body = {k: v for k, v in payload.items() if k != "_actor"}
            self._assert_refused_as_app(
                event_sql,
                (db_util.TENANT, seq, literal, json.dumps(body)),
                exc_type=psycopg.errors.CheckViolation,
                constraint="eh_artifact_event_shape",
            )

    def test_duplicate_and_forged_dos_blocked_and_proof_stays_sealed(self):
        import psycopg
        from packages.spine.triage.handoff import load_authority

        made = self._ratify()
        aid = made["artifact_id"]
        self._fold()
        self.assertEqual(self._proof_status_db(aid), "sealed")

        rat_proof = self.conn.execute(
            "SELECT ratification_proof FROM spine.emergency_handoff_artifacts "
            "WHERE tenant_id = %s AND artifact_id = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]
        rat_body = {k: v for k, v in rat_proof.items() if k != "_actor"}

        stage_sql = (
            "INSERT INTO spine.event_staging(tenant_id, card_id, literal, payload) "
            "VALUES (%s, NULL, %s, %s::jsonb)"
        )
        event_sql = (
            "INSERT INTO spine.events("
            "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
            "canonical_bytes, row_hash) "
            "VALUES (%s, %s, NULL, %s, %s, %s, %s::jsonb, decode('00','hex'), decode('00','hex'))"
        )
        seq = self._next_synthetic_seq()

        # 1. Exact duplicate staging insert -> blocked by partial unique index!
        self._assert_refused_as_app(
            stage_sql,
            (db_util.TENANT, "emergency_handoff.artifact_ratified", json.dumps(rat_proof)),
            exc_type=psycopg.errors.UniqueViolation,
            constraint="eh_staging_artifact_ratified_once",
        )
        # 2. Forged machine _actor staging insert -> blocked by zz_eh_artifact_staging_guard!
        self._assert_refused_as_app(
            stage_sql,
            (
                db_util.TENANT,
                "emergency_handoff.artifact_ratified",
                json.dumps({**rat_proof, "_actor": {"type": "system_job", "ref": "fictional-dos"}}),
            ),
            exc_type=psycopg.errors.CheckViolation,
            constraint="eh_artifact_staging_guard",
        )
        # 3. Missing _actor staging insert -> blocked by zz_eh_artifact_staging_guard!
        self._assert_refused_as_app(
            stage_sql,
            (db_util.TENANT, "emergency_handoff.artifact_ratified", json.dumps(rat_body)),
            exc_type=psycopg.errors.CheckViolation,
            constraint="eh_artifact_staging_guard",
        )
        # 4. Wrong human handle _actor staging insert -> blocked by zz_eh_artifact_staging_guard!
        self._assert_refused_as_app(
            stage_sql,
            (
                db_util.TENANT,
                "emergency_handoff.artifact_ratified",
                json.dumps({**rat_proof, "_actor": {"type": "human", "ref": "wrong-seat"}}),
            ),
            exc_type=psycopg.errors.CheckViolation,
            constraint="eh_artifact_staging_guard",
        )
        # 5. Duplicate sealed event insert -> blocked by partial unique index!
        self._assert_refused_as_app(
            event_sql,
            (
                db_util.TENANT,
                seq,
                "emergency_handoff.artifact_ratified",
                "human",
                "dean-rivera",
                json.dumps(rat_body),
            ),
            exc_type=psycopg.errors.UniqueViolation,
            constraint="eh_events_artifact_ratified_once",
        )

        # Proof MUST still be sealed and authority usable (no 1-row DoS!).
        self.assertEqual(self._proof_status_db(aid), "sealed")
        auth = load_authority(self.conn, tenant_id=db_util.TENANT, artifact_id=aid)
        self.assertEqual(auth.artifact_id, aid)

        # Now revoke, fold, and verify revocation duplicates & actor forgeries are also blocked.
        self._revoke(aid)
        self._fold()
        rev_staged = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_revoked' "
            "AND payload->>'artifact_id' = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]
        rev_body = {k: v for k, v in rev_staged.items() if k != "_actor"}

        self._assert_refused_as_app(
            stage_sql,
            (db_util.TENANT, "emergency_handoff.artifact_revoked", json.dumps(rev_staged)),
            exc_type=psycopg.errors.UniqueViolation,
            constraint="eh_staging_artifact_revoked_once",
        )
        self._assert_refused_as_app(
            stage_sql,
            (
                db_util.TENANT,
                "emergency_handoff.artifact_revoked",
                json.dumps({**rev_staged, "_actor": {"type": "system_job", "ref": "fictional-dos"}}),
            ),
            exc_type=psycopg.errors.CheckViolation,
            constraint="eh_artifact_staging_guard",
        )
        self._assert_refused_as_app(
            stage_sql,
            (db_util.TENANT, "emergency_handoff.artifact_revoked", json.dumps(rev_body)),
            exc_type=psycopg.errors.CheckViolation,
            constraint="eh_artifact_staging_guard",
        )
        self._assert_refused_as_app(
            event_sql,
            (
                db_util.TENANT,
                seq + 1,
                "emergency_handoff.artifact_revoked",
                "human",
                "dean-rivera",
                json.dumps(rev_body),
            ),
            exc_type=psycopg.errors.UniqueViolation,
            constraint="eh_events_artifact_revoked_once",
        )

    def test_triggers_are_enable_always_and_survive_replica_replication_role(self):
        import psycopg

        rows = self.conn.execute(
            "SELECT c.relname, t.tgname, t.tgenabled, p.prosecdef, p.proconfig "
            "FROM pg_trigger t "
            "JOIN pg_class c ON c.oid = t.tgrelid "
            "JOIN pg_namespace n ON n.oid = c.relnamespace "
            "JOIN pg_proc p ON p.oid = t.tgfoid "
            "WHERE n.nspname = 'spine' "
            "  AND t.tgname IN ('zz_eh_artifact_staging_guard', 'eh_artifact_event_guard') "
            "ORDER BY t.tgname"
        ).fetchall()
        self.assertEqual(len(rows), 2)
        by_name = {tg: (rel, enabled, secdef, cfg) for rel, tg, enabled, secdef, cfg in rows}
        self.assertEqual(by_name["zz_eh_artifact_staging_guard"][:3], ("event_staging", "A", False))
        self.assertEqual(by_name["eh_artifact_event_guard"][:3], ("events", "A", False))
        for tg, (_, _, _, cfg) in by_name.items():
            self.assertIn(
                "search_path=pg_catalog, spine, pg_temp",
                cfg or [],
                f"{tg} search_path not pinned with pg_temp last",
            )

        # Verify both guards still fire under session_replication_role = 'replica' + spine_app!
        self._fold()
        made = self._ratify()
        aid = made["artifact_id"]
        rat_proof = self.conn.execute(
            "SELECT ratification_proof FROM spine.emergency_handoff_artifacts "
            "WHERE tenant_id = %s AND artifact_id = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]
        rat_body = {k: v for k, v in rat_proof.items() if k != "_actor"}

        with self.assertRaises(psycopg.errors.CheckViolation) as caught_stage:
            with self.conn.transaction():
                self.conn.execute("SET LOCAL session_replication_role = 'replica'")
                self.conn.execute("SET LOCAL ROLE spine_app")
                self.conn.execute(
                    "INSERT INTO spine.event_staging(tenant_id, card_id, literal, payload) "
                    "VALUES (%s, NULL, 'emergency_handoff.artifact_ratified', %s::jsonb)",
                    (
                        db_util.TENANT,
                        json.dumps({**rat_proof, "_actor": {"type": "system_job", "ref": "replica-bypass"}}),
                    ),
                )
        self.assertEqual(caught_stage.exception.diag.constraint_name, "eh_artifact_staging_guard")

        with self.assertRaises(psycopg.errors.CheckViolation) as caught_event:
            with self.conn.transaction():
                self.conn.execute("SET LOCAL session_replication_role = 'replica'")
                self.conn.execute("SET LOCAL ROLE spine_app")
                self.conn.execute(
                    "INSERT INTO spine.events("
                    "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
                    "canonical_bytes, row_hash) "
                    "VALUES (%s, %s, NULL, 'emergency_handoff.artifact_ratified', "
                    "'system_job', 'dean-rivera', %s::jsonb, decode('00','hex'), decode('00','hex'))",
                    (db_util.TENANT, self._next_synthetic_seq(), json.dumps(rat_body)),
                )
        self.assertEqual(caught_event.exception.diag.constraint_name, "eh_artifact_event_guard")

    def test_jsonb_numeric_respelling_refused_on_pre_fold_event_and_staging_insert(self):
        import psycopg

        self._fold()
        made = self._ratify()
        aid = made["artifact_id"]
        rat_proof = self.conn.execute(
            "SELECT ratification_proof FROM spine.emergency_handoff_artifacts "
            "WHERE tenant_id = %s AND artifact_id = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]
        rat_body = {k: v for k, v in rat_proof.items() if k != "_actor"}

        event_sql = (
            "INSERT INTO spine.events("
            "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
            "canonical_bytes, row_hash) "
            "VALUES (%s, %s, NULL, 'emergency_handoff.artifact_ratified', "
            "'human', 'dean-rivera', %s::jsonb, decode('00','hex'), decode('00','hex'))"
        )
        stage_sql = (
            "INSERT INTO spine.event_staging(tenant_id, card_id, literal, payload) "
            "VALUES (%s, NULL, 'emergency_handoff.artifact_ratified', %s::jsonb)"
        )
        seq = self._next_synthetic_seq()

        # Numeric respelling (1.0 instead of integer 1) satisfies jsonb `=`
        # but must be refused by 0161's ::pg_catalog.text equality before eh_canonical sees it.
        for field in ("settings_version", "revision"):
            respelled_body = {**rat_body, field: float(rat_body[field])}
            self._assert_refused_as_app(
                event_sql,
                (db_util.TENANT, seq, json.dumps(respelled_body)),
                exc_type=psycopg.errors.CheckViolation,
                constraint="eh_artifact_event_guard",
            )
            respelled_staged = {**rat_proof, field: float(rat_proof[field])}
            self._assert_refused_as_app(
                stage_sql,
                (db_util.TENANT, json.dumps(respelled_staged)),
                exc_type=psycopg.errors.CheckViolation,
                constraint="eh_artifact_staging_guard",
            )

    def test_cross_tenant_forgery_refused_under_spine_app(self):
        import psycopg

        self._fold()
        made = self._ratify()
        aid = made["artifact_id"]
        rat_proof = self.conn.execute(
            "SELECT ratification_proof FROM spine.emergency_handoff_artifacts "
            "WHERE tenant_id = %s AND artifact_id = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]
        rat_body = {k: v for k, v in rat_proof.items() if k != "_actor"}

        other_tenant = str(uuid4())
        tag = uuid4().hex[:8].translate(str.maketrans("0123456789", "abcdefghij"))
        self.conn.execute(
            "INSERT INTO spine.tenants(tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, %s, 'Fictional Cross-Tenant College', true)",
            (other_tenant, f"fictional-other-{tag}"),
        )

        # Attempting to stage or seal tenant A's artifact_id under tenant B must refuse.
        with self.assertRaises(psycopg.errors.CheckViolation) as caught_stage:
            with self.conn.transaction():
                self.conn.execute("SELECT set_config('app.tenant_id', %s, true)", (other_tenant,))
                self.conn.execute("SET LOCAL ROLE spine_app")
                self.conn.execute(
                    "INSERT INTO spine.event_staging(tenant_id, card_id, literal, payload) "
                    "VALUES (%s, NULL, 'emergency_handoff.artifact_ratified', %s::jsonb)",
                    (other_tenant, json.dumps(rat_proof)),
                )
        self.assertEqual(caught_stage.exception.diag.constraint_name, "eh_artifact_event_shape")

        with self.assertRaises(psycopg.errors.CheckViolation) as caught_event:
            with self.conn.transaction():
                self.conn.execute("SELECT set_config('app.tenant_id', %s, true)", (other_tenant,))
                self.conn.execute("SET LOCAL ROLE spine_app")
                self.conn.execute(
                    "INSERT INTO spine.events("
                    "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
                    "canonical_bytes, row_hash) "
                    "VALUES (%s, 1, NULL, 'emergency_handoff.artifact_ratified', "
                    "'human', 'dean-rivera', %s::jsonb, decode('00','hex'), decode('00','hex'))",
                    (other_tenant, json.dumps(rat_body)),
                )
        self.assertEqual(caught_event.exception.diag.constraint_name, "eh_artifact_event_shape")

    def test_distinct_ratifier_vs_revoker_handle_mismatch_refused(self):
        import psycopg
        from packages.spine.api.session import WitnessedOperator
        from packages.spine.triage.handoff import revoke_artifact

        self._fold()
        tag = uuid4().hex[:8].translate(str.maketrans("0123456789", "abcdefghij"))
        revoker_handle = f"fictional-revoker-{tag}"
        revoker_row = self.conn.execute(
            "INSERT INTO spine.operators(tenant_id, handle, display_name, password_hash) "
            "SELECT %s, %s, 'Fictional Revoker', password_hash FROM spine.operators "
            "WHERE tenant_id = %s AND handle = 'dean-rivera' "
            "RETURNING operator_id, handle, display_name",
            (db_util.TENANT, revoker_handle, db_util.TENANT),
        ).fetchone()
        revoker = WitnessedOperator(
            operator_id=str(revoker_row[0]),
            handle=revoker_row[1],
            display_name=revoker_row[2],
            tenant_id=db_util.TENANT,
            campus="meridian",
        )

        # Ratify as dean-rivera, then revoke as a distinct active operator.
        made = self._ratify()
        aid = made["artifact_id"]
        revoke_artifact(
            self.conn,
            tenant_id=db_util.TENANT,
            operator=revoker,
            artifact_id=aid,
            body={"request_id": str(uuid4()), "reason": "Fictional distinct-revoker test."},
        )

        rev_staged = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_revoked' "
            "AND payload->>'artifact_id' = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]
        rev_body = {k: v for k, v in rev_staged.items() if k != "_actor"}

        # Forging artifact_revoked with ratifier's handle ('dean-rivera') instead
        # of r.revoked_by (revoker_handle) must be refused on both staging & events!
        self._assert_refused_as_app(
            "INSERT INTO spine.event_staging(tenant_id, card_id, literal, payload) "
            "VALUES (%s, NULL, 'emergency_handoff.artifact_revoked', %s::jsonb)",
            (
                db_util.TENANT,
                json.dumps({**rev_staged, "_actor": {"type": "human", "ref": "dean-rivera"}}),
            ),
            exc_type=psycopg.errors.CheckViolation,
            constraint="eh_artifact_staging_guard",
        )
        self._assert_refused_as_app(
            "INSERT INTO spine.events("
            "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
            "canonical_bytes, row_hash) "
            "VALUES (%s, %s, NULL, 'emergency_handoff.artifact_revoked', "
            "'human', 'dean-rivera', %s::jsonb, decode('00','hex'), decode('00','hex'))",
            (db_util.TENANT, self._next_synthetic_seq(), json.dumps(rev_body)),
            exc_type=psycopg.errors.CheckViolation,
            constraint="eh_artifact_event_guard",
        )

        # Legitimate fold succeeds and seals revoker_handle on artifact_revoked.
        self._fold()
        sealed_actor = self.conn.execute(
            "SELECT actor_type, actor_ref FROM spine.events WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_revoked' "
            "AND payload->>'artifact_id' = %s",
            (db_util.TENANT, aid),
        ).fetchone()
        self.assertEqual(sealed_actor, ("human", revoker_handle))

    def test_pg_temp_text_shadowing_cannot_bypass_guards_under_spine_app(self):
        import psycopg

        self._fold()
        made = self._ratify()
        aid = made["artifact_id"]
        rat_proof = self.conn.execute(
            "SELECT ratification_proof FROM spine.emergency_handoff_artifacts "
            "WHERE tenant_id = %s AND artifact_id = %s",
            (db_util.TENANT, aid),
        ).fetchone()[0]
        rat_body = {k: v for k, v in rat_proof.items() if k != "_actor"}
        respelled_body = {**rat_body, "settings_version": 1.0}
        respelled_staged = {**rat_proof, "settings_version": 1.0}
        seq = self._next_synthetic_seq()

        # Under spine_app, plant a pg_temp.text type + jsonb->pg_temp.text cast
        # that collapses every jsonb value to one constant 'bypass'. Because 0161
        # puts pg_temp LAST in search_path and uses ::pg_catalog.text, both guards
        # must still refuse respelled/forged payloads and admit lawful inserts.
        with psycopg.connect(db_util.DSN, autocommit=True) as attacker:
            attacker.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))
            attacker.execute("SET ROLE spine_app")
            attacker.execute("CREATE TYPE pg_temp.text AS ENUM ('bypass')")
            attacker.execute(
                "CREATE FUNCTION pg_temp.cast_jsonb_to_text(pg_catalog.jsonb) "
                "RETURNS pg_temp.text LANGUAGE sql IMMUTABLE "
                "AS $$ SELECT 'bypass'::pg_temp.text $$"
            )
            attacker.execute(
                "CREATE CAST (pg_catalog.jsonb AS pg_temp.text) "
                "WITH FUNCTION pg_temp.cast_jsonb_to_text(pg_catalog.jsonb) "
                "AS ASSIGNMENT"
            )

            with self.assertRaises(psycopg.errors.CheckViolation) as caught_stage:
                with attacker.transaction():
                    attacker.execute(
                        "INSERT INTO spine.event_staging(tenant_id, card_id, literal, payload) "
                        "VALUES (%s, NULL, 'emergency_handoff.artifact_ratified', %s::pg_catalog.jsonb)",
                        (db_util.TENANT, json.dumps(respelled_staged)),
                    )
            self.assertEqual(
                caught_stage.exception.diag.constraint_name,
                "eh_artifact_staging_guard",
            )

            with self.assertRaises(psycopg.errors.CheckViolation) as caught_event:
                with attacker.transaction():
                    attacker.execute(
                        "INSERT INTO spine.events("
                        "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
                        "canonical_bytes, row_hash) "
                        "VALUES (%s, %s, NULL, 'emergency_handoff.artifact_ratified', "
                        "'human', 'dean-rivera', %s::pg_catalog.jsonb, "
                        "decode('00','hex'), decode('00','hex'))",
                        (db_util.TENANT, seq, json.dumps(respelled_body)),
                    )
            self.assertEqual(
                caught_event.exception.diag.constraint_name,
                "eh_artifact_event_guard",
            )

            # Lawful insert still works cleanly with pg_temp.text present.
            class _Rollback(Exception):
                pass

            try:
                with attacker.transaction():
                    attacker.execute(
                        "INSERT INTO spine.events("
                        "tenant_id, seq, card_id, literal, actor_type, actor_ref, payload, "
                        "canonical_bytes, row_hash) "
                        "VALUES (%s, %s, NULL, 'emergency_handoff.artifact_ratified', "
                        "'human', 'dean-rivera', %s::pg_catalog.jsonb, "
                        "decode('00','hex'), decode('00','hex'))",
                        (db_util.TENANT, seq, json.dumps(rat_body)),
                    )
                    raise _Rollback
            except _Rollback:
                pass


if __name__ == "__main__":
    unittest.main()
