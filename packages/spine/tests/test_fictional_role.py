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
        owner = connection(True, "", "", True, True, True, True, True)
        with (patch.dict(os.environ, {"SPINE_MIGRATE_DATABASE_URL": "fictional owner connection",
                                     "SPINE_DATABASE_URL": "fictional app connection"}, clear=True),
              patch.object(fictional_role.psycopg, "connect", return_value=owner) as connect,
              contextlib.redirect_stdout(io.StringIO()) as output):
            owner.__enter__.return_value = owner
            self.assertEqual(fictional_role.main(["--database", "fictional"]), 0)
        connect.assert_called_once_with("fictional owner connection", connect_timeout=10)
        sql = [call.args[0] for call in owner.execute.call_args_list]
        self.assertTrue(any(
            "WHERE (datallowconn OR NOT datistemplate)" in statement
            and "datname NOT IN (current_database(), 'postgres')" in statement
            and "datistemplate AND datname IN ('template0', 'template1')" in statement
            and "datname = 'rdsadmin' AND pg_get_userbyid(datdba) = 'rdsadmin'" in statement
            for statement in sql
        ))
        self.assertTrue(any(
            "WHERE (datallowconn OR NOT datistemplate OR datname = 'template1')" in statement
            and "datname <> current_database()" in statement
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
        self.assertTrue(any(
            "count(*) FILTER (WHERE set_option OR inherit_option) = 1" in statement
            and "member = current_user::regrole" in statement
            for statement in sql
        ))
        self.assertIn("ALTER ROLE spine_app LOGIN", sql)
        self.assertIn("GRANT spine_console_reader TO spine_app WITH SET TRUE, INHERIT FALSE", sql)
        self.assertIn("REVOKE spine_console_reader FROM CURRENT_USER", sql)
        self.assertNotIn("PASSWORD", "\n".join(sql))
        self.assertNotIn("fictional owner connection", output.getvalue())
        self.assertNotIn("fictional app connection", output.getvalue())

    def test_wrong_target_shared_cluster_or_nonsynthetic_data_refuses_before_writes(self):
        scenarios = (
            (False,),
            (True, "closed_campus"),
            (True, "", "postgres, template1"),
            (True, "", "", False),
            (True, "", "", True, False),
            (True, "", "", True, True, False),
            (True, "", "", True, True, True, False),
        )
        for answers in scenarios:
            with self.subTest(answers=answers):
                owner = connection(*answers)
                with self.assertRaises(fictional_role.Refused) as ctx:
                    fictional_role.enable_fictional_role(owner, database="fictional")
                if answers == (True, "closed_campus"):
                    self.assertIn("closed_campus", str(ctx.exception))
                if answers == (True, "", "postgres, template1"):
                    self.assertIn("postgres, template1", str(ctx.exception))
                sql = [call.args[0] for call in owner.execute.call_args_list]
                self.assertFalse(any(statement.startswith(("ALTER ROLE", "GRANT", "REVOKE")) for statement in sql))

    def test_non_idle_transaction_status_refuses_before_starting_transaction(self):
        for status in (
            fictional_role.psycopg.pq.TransactionStatus.INTRANS,
            fictional_role.psycopg.pq.TransactionStatus.INERROR,
        ):
            with self.subTest(status=status):
                owner = connection(True, "", "", True, True, True, True, True)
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
