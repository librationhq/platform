"""The reader the mint's stand-ins share sees a wrong row: a column fed from
another one's array, a value missing, a person twice. DB-free."""
import unittest

from packages.spine.tests.mint_statement import minted_rows

COLUMNS = ("tenant_id, notice_id, recipient_ref, channel, endpoint, state, "
           "created_at, updated_at")
ARRAYS = ", ".join(["%s::text[]"] * 4)


def _sql(taken="leg.recipient_ref, leg.channel, leg.endpoint, leg.state"):
    return (f"INSERT INTO spine.delivery_projections ({COLUMNS}) SELECT %s, "
            f"%s, {taken}, %s, %s FROM unnest({ARRAYS}) AS "
            "leg(recipient_ref, channel, endpoint, state)")


def _args(people=("m-1", "m-2"), endpoints=("+12015550101", None)):
    return ("campus", "notice", "then", "then", list(people), ["sms", "sms"],
            list(endpoints), ["queued", "endpoint_suppressed"])


class MintStatement(unittest.TestCase):
    def test_every_row_comes_out_under_the_names_of_its_columns(self):
        rows = minted_rows(_sql(), _args())
        self.assertEqual(
            [(r["recipient_ref"], r["channel"], r["endpoint"], r["state"],
              r["created_at"]) for r in rows],
            [("m-1", "sms", "+12015550101", "queued", "then"),
             ("m-2", "sms", None, "endpoint_suppressed", "then")])

    def test_a_column_fed_from_another_array_shows_in_the_row(self):
        crossed = _sql("leg.endpoint, leg.channel, leg.recipient_ref, "
                       "leg.state")
        self.assertEqual(
            minted_rows(crossed, _args(endpoints=("a", "b")))[0]
            ["recipient_ref"], "a")

    def test_what_the_table_refuses_is_refused(self):
        for name, args in (
                ("a person twice", _args(people=("m-1", "m-1"))),
                ("no person", _args(people=("m-1", None)))):
            with self.subTest(name), self.assertRaisesRegex(
                    AssertionError, "the table refuses"):
                minted_rows(_sql(), args)

    def test_a_shorter_array_and_another_statement_are_refused(self):
        with self.assertRaises(ValueError):
            minted_rows(_sql(), _args(people=("m-1",)))
        with self.assertRaisesRegex(AssertionError, "not the statement"):
            minted_rows(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id)"
                " VALUES (%s, %s)", ("campus", "notice"))
        with self.assertRaisesRegex(AssertionError, "do not match"):
            minted_rows(_sql(), _args()[1:])


if __name__ == "__main__":
    unittest.main()
