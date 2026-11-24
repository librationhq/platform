"""THE ATTACK ON THE CLOSED-LISTS GUARD (#923), ROUND ONE: where the derivation is green while the code writes or
reads an entry it never derived, and where it is red on correct code.

The guard (`test_closed_lists_hold_what_code_writes`) derives every page subject kind the product writes and every
send-policy key it reads, and fails when the live CHECK does not admit one. Its law: whatever it cannot read FAILS
with a sentence, never skips; a local variable is named as one of those. Each test below plants a tree (or, for the
database's own code, a function in a transaction that is rolled back) and asks the guard's own functions what they
derived. A test that fails plainly is a BLOCKING defect; a test marked as an expected failure is OPEN and its mark
names what it waits for.

All data is fictional; every planted kind and key is named `planted_...` or `zz_...`.
"""
from __future__ import annotations

import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_closed_lists_hold_what_code_writes as law  # noqa: E402


def derive(files: dict[str, str]) -> law.Derived:
    with tempfile.TemporaryDirectory() as root:
        for path, text in files.items():
            full = os.path.join(root, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(text)
        return law.derive(root)


#: The page writer as `paging._page` writes, with one variant a later change could add: a reopened subject is paged
#: under its own kind, chosen inside the writer.
REBINDING_WRITER = '''
def _page(conn, *, tenant_id, subject_kind, subject_id, reopened=False):
    if reopened:
        subject_kind = "planted_reopened"
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id) VALUES (%s, %s, %s)",
            (tenant_id, subject_kind, subject_id))


def sweep(conn):
    _page(conn, tenant_id=1, subject_kind="fold_quarantine", subject_id=2, reopened=True)
'''

#: A wrapper over the real writer's shape that builds the kind from the one it is given.
REBUILDING_WRAPPER = law.WRITER + '''

def arm(conn, kind, urgent=False):
    if urgent:
        kind = f"{kind}_urgent"
    _page(conn, tenant_id=1, subject_kind=kind, subject_id=2)


def sweep(conn):
    arm(conn, "fold_quarantine", urgent=True)
'''

#: A clock reader in `escalation._clock_minutes`'s shape that swaps the key it is given.
REBINDING_KEY_READER = '''
def _clock(cur, key, backup=False):
    if backup:
        key = "planted_backup_clock"
    cur.execute("SELECT value FROM spine.send_policy WHERE policy_key = %s ORDER BY version DESC LIMIT 1", (key,))


def sweep(cur):
    _clock(cur, "quiet_hours", backup=True)
'''


class ARebindingIsAValueTheGuardDoesNotFollow(unittest.TestCase):
    def test_a_PARAMETER_REBOUND_before_the_write_is_derived_or_REPORTED(self):
        """BLOCKING. `Index._name` (test_closed_lists_hold_what_code_writes.py, the `if node.id in params` branch)
        follows a parameter to the function's call sites BEFORE it asks whether the function binds that name
        itself, so a parameter the body rebinds (`=`, `+=`, an f-string, a lookup) is read as what the callers
        passed. The value actually written is never derived and nothing is reported: the guard is green. 37 of the
        833 module-level functions in `packages/spine/` (tests excluded) rebind one of their own parameters in
        their own body today (`send_clock = send_clock or wall_clock()` in `notify/send.py`, `by` in
        `appeal.open_appeal`), so it is this product's idiom.
        Run on 4b2f8e95: each case derives only the callers' value (`fold_quarantine`, `quiet_hours`) with
        `unread == []`, and `compare` against the live list finds nothing missing. What it does to a person: a
        change that pages a reopened appeal (or any subject whose kind the writer picks) under a kind a later
        restatement dropped is green on every check, and her page fails at insert time in a started product with
        nobody told; the guard exists to make exactly that red."""
        cases = {
            "the writer rebinds its own subject_kind": ({"packages/spine/paging.py": REBINDING_WRITER},
                                                         "planted_reopened", "kinds"),
            "a wrapper rebuilds the kind it was given": ({"packages/spine/paging.py": REBUILDING_WRAPPER},
                                                          "fold_quarantine_urgent", "kinds"),
            "a key reader swaps the key it was given": ({"packages/spine/clock.py": REBINDING_KEY_READER},
                                                         "planted_backup_clock", "keys"),
        }
        for label, (files, written, which) in cases.items():
            with self.subTest(label):
                got = derive(files)
                derived = getattr(got, which)
                self.assertTrue(
                    written in derived or got.unread,
                    f"the code writes or reads {written!r}; the guard derived {sorted(derived)} and reported nothing "
                    f"unread, so it is green while {written!r} is admitted by no list")


class ARewriteOfTheKindTheGuardDoesNotRead(unittest.TestCase):
    @unittest.expectedFailure
    def test_an_UPSERT_or_a_ROW_FORM_update_that_rewrites_subject_kind_is_REPORTED(self):
        """OPEN (#TBD-a-rewrite-of-the-kind-unread; no product code rewrites `subject_kind` today, and the shapes
        below are not ones a maker reaches for first). The guard's law says an update that rewrites `subject_kind`
        FAILS with a sentence, but `_PAGE_UPDATE` only matches `UPDATE pages ... SET subject_kind =`: an upsert's
        `ON CONFLICT ... DO UPDATE SET subject_kind = ...`, a row-form `SET (subject_kind, card_id) = (...)` and a
        quoted `SET "subject_kind" = ...` are read as nothing. Run undecorated on 4b2f8e95: each derives no
        `planted_rewritten` and `unread == []`. What it does to a person: a page whose kind is rewritten to one the
        list no longer admits is refused at write time with the guard green.
        EXPECTED_FAILURE: #TBD-a-rewrite-of-the-kind-unread, the guard reports every statement that rewrites subject_kind on spine.pages, whatever its form
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_closed_lists_hold_what_code_writes.py
        """
        insert = "INSERT INTO spine.pages (tenant_id, subject_kind) VALUES (%s, 'fold_quarantine') "
        cases = {
            "an upsert with a literal": f'"{insert}ON CONFLICT (tenant_id, subject_id) DO UPDATE SET subject_kind = '
                                        f"'planted_rewritten'\", (1,)",
            "an upsert with a placeholder": f'"{insert}ON CONFLICT (tenant_id, subject_id) DO UPDATE SET subject_kind '
                                            '= %s", (1, "planted_rewritten")',
            "a row-form update": "\"UPDATE spine.pages SET (subject_kind, card_id) = ('planted_rewritten', NULL) "
                                 "WHERE page_id = %s\", (1,)",
            "a quoted column": "'UPDATE spine.pages SET \"subject_kind\" = %s WHERE page_id = %s', "
                               "('planted_rewritten', 1)",
        }
        for label, call in cases.items():
            with self.subTest(label):
                got = derive({"packages/spine/rewrite.py": f"def f(cur):\n    cur.execute({call})\n"})
                self.assertTrue("planted_rewritten" in got.kinds or got.unread,
                                f"derived {sorted(got.kinds)}, unread {got.unread}")


class PlainWordsAreNotSQL(unittest.TestCase):
    @unittest.expectedFailure
    def test_an_ERROR_MESSAGE_or_a_SEAL_PAYLOAD_naming_the_tables_in_plain_words_is_SILENT(self):
        """OPEN (#TBD-plain-words-read-as-sql; a false red, no product string has these words today). The guard
        treats any string with `FROM`/`INTO` before `send_policy`, `INSERT INTO` before `pages`, or the bare word
        `policy_key` as SQL, so an error message that says the clock row "could not be read from
        spine.send_policy", one that says a page "could not insert into spine.pages", and a seal payload that names
        the row it changed (`{"policy_key": ...}`, as `paging.py`'s seals name `"subject_kind"`) each turn it red
        with a sentence about SQL that is not there. Run undecorated on 4b2f8e95: three cases, each one `unread`
        line ("reads or writes send_policy without naming a key", "an insert into pages without a column list",
        "a string names `policy_key` outside any SQL"). What it does to people: a correct change that adds such a
        message or seal is held until its maker rewords product text to please a test.
        EXPECTED_FAILURE: #TBD-plain-words-read-as-sql, the guard reads a string as SQL only when it is a statement, never an English sentence or a payload key
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_closed_lists_hold_what_code_writes.py
        """
        cases = {
            "an error message (send_policy)": "def f():\n    raise LookupError('the clock row could not be read "
                                              "from spine.send_policy')\n",
            "an error message (pages)": "def f():\n    raise RuntimeError('could not insert into spine.pages: the page "
                                        "clock is unset')\n",
            "a seal payload naming the policy row": "import json\ndef f(cur):\n    cur.execute('INSERT INTO "
                                                    "spine.event_staging (tenant_id, literal, payload) VALUES (%s, %s, "
                                                    "%s)', (1, 'policy.changed', json.dumps({'policy_key': "
                                                    "'global_send_freeze'})))\n",
        }
        for label, source in cases.items():
            with self.subTest(label):
                self.assertEqual(derive({"packages/spine/words.py": source}).unread, [])


class TheDatabasesOwnCodeInSQLStandardForm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @unittest.expectedFailure
    def test_a_SQL_STANDARD_function_body_that_writes_a_page_or_reads_a_key_is_READ(self):
        """OPEN (#TBD-sql-standard-bodies-unread; no migration in db/migrations writes a function with a
        SQL-standard body today). `database_code` reads `pg_proc.prosrc`, which PostgreSQL leaves EMPTY for a
        function written with a SQL-standard body (`BEGIN ATOMIC ... END` or `RETURN ...`; the parsed body is in
        `prosqlbody`). The guard's law says a page write in the database's own code fails and a literal key there
        is derived; for these bodies neither happens. Run undecorated on 4b2f8e95 (PostgreSQL 18.7): the
        `BEGIN ATOMIC` function that inserts a `zz_db_kind` page gives `unread == []`, and the `RETURN` function
        that reads `zz_db_key` adds no key; the same bodies written with `AS $$ ... $$` are read (control below).
        What it does to a person: a migration whose trigger or function pages someone under a kind the list does
        not admit is green, and the page fails when the function runs.
        EXPECTED_FAILURE: #TBD-sql-standard-bodies-unread, the guard reads a database function written with a SQL-standard body as it reads one written as a string
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_closed_lists_hold_what_code_writes.py
        """
        page = ("INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, contact_ref, channel, ack_deadline) "
                "VALUES (t, 'zz_db_kind', t, 'zz-contact', 'seam', now());")
        key = "(SELECT value FROM spine.send_policy WHERE policy_key = 'zz_db_key')"
        forms = {
            "string bodies (the control)": (
                f"CREATE FUNCTION spine.zz_page_it(t uuid) RETURNS void LANGUAGE plpgsql AS $$ BEGIN {page} END $$; "
                f"CREATE FUNCTION spine.zz_clock() RETURNS jsonb LANGUAGE sql STABLE AS $$ SELECT {key} $$"),
            "SQL-standard bodies": (
                f"CREATE FUNCTION spine.zz_page_it(t uuid) RETURNS void LANGUAGE sql BEGIN ATOMIC {page} END; "
                f"CREATE FUNCTION spine.zz_clock() RETURNS jsonb LANGUAGE sql STABLE RETURN {key}"),
        }
        seen = {}
        with psycopg.connect(db_util.DSN) as conn:
            for label, ddl in forms.items():
                with conn.cursor() as cur:
                    cur.execute(ddl)
                    got = law.Derived()
                    law.database_code(cur, got)
                conn.rollback()
                seen[label] = (any("zz_page_it" in u for u in got.unread), "zz_db_key" in got.keys)
        self.assertEqual(seen["string bodies (the control)"], (True, True), "fixture: the control is read")
        self.assertEqual(seen["SQL-standard bodies"], (True, True),
                         "a SQL-standard function that writes a page is not reported, or its key is not derived")


if __name__ == "__main__":
    unittest.main()
