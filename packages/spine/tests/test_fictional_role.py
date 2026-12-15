"""Offline checks of the dedicated fictional database activation entry."""
import contextlib
import io
import os
import unittest
from unittest.mock import MagicMock, patch

from infra import fictional_role


def connection(*answers):
    conn = MagicMock()
    conn.execute.return_value.fetchone.side_effect = [(answer,) for answer in answers]
    return conn


class FictionalRole(unittest.TestCase):
    def test_the_cli_uses_the_owner_connection_and_moves_only_the_reader_membership(self):
        owner = connection(True, True, [], True, True, True, True, True)
        owner_dsn = "postgresql://owner:fiction_owner_pw@rds.example.edu:5432/fictional?sslmode=verify-full"
        app_dsn = "postgresql://spine_app:fiction_app_pw@rds.example.edu:5432/fictional?sslmode=verify-full"
        seen_env = {}

        def fake_connect(*args, **kwargs):
            seen_env.update(os.environ)
            return owner

        with (patch.dict(os.environ, {"SPINE_MIGRATE_DATABASE_URL": owner_dsn,
                                     "SPINE_DATABASE_URL": app_dsn}, clear=True),
              patch.object(fictional_role.psycopg, "connect", side_effect=fake_connect) as connect,
              contextlib.redirect_stdout(io.StringIO()) as output):
            owner.__enter__.return_value = owner
            self.assertEqual(fictional_role.main(["--database", "fictional"]), 0)
        connect.assert_called_once_with("", connect_timeout=10)
        self.assertEqual(seen_env.get("PGHOST"), "rds.example.edu")
        self.assertEqual(seen_env.get("PGPORT"), "5432")
        self.assertEqual(seen_env.get("PGDATABASE"), "fictional")
        self.assertEqual(seen_env.get("PGUSER"), "owner")
        self.assertEqual(seen_env.get("PGPASSWORD"), "fiction_owner_pw")
        self.assertEqual(seen_env.get("PGSSLMODE"), "verify-full")
        self.assertEqual(seen_env.get("PGCLIENTENCODING"), "UTF8")
        self.assertNotIn("SPINE_MIGRATE_DATABASE_URL", seen_env)
        sql = [call.args[0] for call in owner.execute.call_args_list]
        self.assertTrue(any(
            "WHERE datallowconn" in statement
            and "datname NOT IN (current_database(), 'postgres')" in statement
            and "datistemplate AND datname IN ('template0', 'template1')" in statement
            and "datname = 'rdsadmin' AND pg_get_userbyid(datdba) = 'rdsadmin'" in statement
            for statement in sql
        ))
        self.assertTrue(any(
            "datname <> current_database()" in statement
            and "has_database_privilege('spine_app', oid, 'CONNECT')" in statement
            for statement in sql
        ))
        self.assertFalse(any("row_security = off" in statement for statement in sql))
        self.assertIn("LOCK TABLE spine.tenants IN ACCESS EXCLUSIVE MODE", sql)
        self.assertIn("ALTER TABLE spine.tenants NO FORCE ROW LEVEL SECURITY", sql)
        self.assertIn("ALTER TABLE spine.tenants FORCE ROW LEVEL SECURITY", sql)
        self.assertEqual(
            sum("relrowsecurity AND relforcerowsecurity" in statement for statement in sql),
            2,
        )
        self.assertTrue(any("count(*) = 1 AND bool_and(tenant_id = %s AND synthetic)" in statement for statement in sql))
        self.assertTrue(any("member = app.oid" in statement and "roleid <> 'spine_console_reader'::regrole" in statement for statement in sql))
        self.assertTrue(any("roleid = 'spine_app'::regrole" in statement and "member <> current_user::regrole" in statement for statement in sql))
        self.assertTrue(any(
            "count(*) FILTER (WHERE set_option OR inherit_option) = 1" in statement
            and "member = current_user::regrole" in statement
            for statement in sql
        ))
        self.assertIn("ALTER ROLE spine_app LOGIN", sql)
        self.assertIn("GRANT spine_console_reader TO spine_app WITH SET TRUE, INHERIT FALSE", sql)
        self.assertIn("REVOKE spine_console_reader FROM CURRENT_USER", sql)
        self.assertNotIn("PASSWORD", "\n".join(sql))
        self.assertNotIn("fiction_owner_pw", output.getvalue())
        self.assertNotIn("fiction_app_pw", output.getvalue())

    def test_wrong_target_shared_cluster_or_nonsynthetic_data_refuses_before_writes(self):
        scenarios = (
            (False,),
            (True, False),
            (True, True, "postgres, template1"),
            (True, True, "", False),
            (True, True, "", True, False),
            (True, True, "", True, True, False),
            (True, True, "", True, True, True, False),
        )
        for answers in scenarios:
            with self.subTest(answers=answers):
                owner = connection(*answers)
                with self.assertRaises(fictional_role.Refused) as ctx:
                    fictional_role.enable_fictional_role(owner, database="fictional")
                if answers == (True, True, "postgres, template1"):
                    self.assertIn("postgres, template1", str(ctx.exception))
                sql = [call.args[0] for call in owner.execute.call_args_list]
                self.assertFalse(any(statement.startswith(("ALTER ROLE", "GRANT", "REVOKE")) for statement in sql))

    def test_non_idle_transaction_status_refuses_before_starting_transaction(self):
        for status in (
            fictional_role.psycopg.pq.TransactionStatus.INTRANS,
            fictional_role.psycopg.pq.TransactionStatus.INERROR,
        ):
            with self.subTest(status=status):
                owner = connection(True, True, "", True, True, True, True, True)
                owner.info.transaction_status = status
                with self.assertRaisesRegex(fictional_role.Refused, "idle connection"):
                    fictional_role.enable_fictional_role(owner, database="fictional")
                owner.transaction.assert_not_called()
                owner.execute.assert_not_called()

    def test_runtime_connection_alone_cannot_start_activation(self):
        with (patch.dict(os.environ, {"SPINE_DATABASE_URL": "fictional app connection"}, clear=True),
              patch.object(fictional_role.psycopg, "connect") as connect,
              contextlib.redirect_stderr(io.StringIO()) as output):
            self.assertEqual(fictional_role.main(["--database", "fictional"]), 2)
        connect.assert_not_called()
        self.assertNotIn("fictional app connection", output.getvalue())


if __name__ == "__main__":
    unittest.main()
