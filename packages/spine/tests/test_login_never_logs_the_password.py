# LOGIN-LOG-1 — THE CONSOLE PASSWORD NEVER REACHES THE DATABASE, SO NO SERVER
# LOG CAN CARRY IT.
#
# The defect this witnesses (door 5029's A3; investigator 5093 drove it on the
# shipped image): the T0 login verified the password IN SQL,
# `password_hash = crypt(%s, password_hash)`, so the plaintext travelled to
# PostgreSQL as bind parameter `$3`. With the image's defaults nothing is
# logged; with `log_statement = 'all'` or `log_min_duration_statement = 0` the
# server writes `$3 = '<the password>'` into its log on every login, right or
# wrong, and an application role cannot lower those settings on a managed
# database. Only the code can keep the password out of the database.
#
# THE FAILURE MODES, WRITTEN BEFORE THE CURE:
#   F1  the password reaches the server and its log — for the right password,
#       a wrong one, and an unknown handle alike;
#   F2  a cure moves the leak into the application's own log — a logging
#       record, or a line the process writes to its stdout or stderr (read
#       at the file-descriptor level, round 2: door 5110's A1 drove a print
#       to stderr green against round 1's logging-only capture);
#   F3  a stored hash that passes `operators_hash_is_bcrypt` (`^\$2[aby]?\$`)
#       but is not a hash answers 500, not the one flat refusal (main: 500,
#       measured by 5093);
#   F4  a password longer than bcrypt's 72 bytes — which pgcrypto truncated
#       when it made the hash and again when it verified — is refused by a
#       verifier that raises past 72 bytes (bcrypt 5.0.0 does, measured);
#   F5  the cut is made in characters, not bytes, so a multibyte password past
#       72 bytes (40 characters, 80 bytes) is refused (door 5109's A1: a
#       character cut left round 1's ASCII-only witness green).
# Every password the drive sends is asserted absent, not only three (door
# 5109's A8).
#
# F1's POSITIVE CONTROL: the handles, bound beside the password, DO appear in a
# `Parameters:` line, so the log was live and carrying parameters when the
# absence was read. Logging is raised as high as it goes AFTER the seats are
# made, because the seating insert sends its own fictional password to the
# database on purpose (pgcrypto makes the hashes, exactly as 0092's seeds were
# made, so the verifier is witnessed against the format already stored).
#
# NOT WITNESSED, named: the latency shape (an unknown handle skips bcrypt, as it
# did before — `login`'s docstring carries it); what the deployment's own log
# settings are (theirs, not the code's); a password written through a
# `sys.stdout`/`sys.stderr` that a runner has REPLACED with a Python object
# (`unittest -b`) never reaches the descriptors this reads; a password sent to
# SQL encoded (hex, base64, bytea) escapes the substring check; a non-constant-
# time compare (`hashpw(...) == stored`) stays green (door 5110's A4); a
# logger set to propagate=False that owns a FileHandler sends its records to
# a file which neither the root-logger capture nor the descriptor read ever
# sees (door 5110's round-2 A1); a grep of packages/spine outside its tests
# finds neither FileHandler nor propagate=False (with or without spaces).
import logging
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

URL = "/api/console/session/login"
SEAT = "fiction-seat-5105"
GHOST = "fiction-ghost-5105"          # no such seat
BROKEN = "fiction-broken-5105"        # a seat whose stored hash is not a hash
LONG = "fiction-long-5105"            # a seat whose password is past 72 bytes
MULTI = "fiction-multi-5105"          # the same, in two-byte characters
PW = "fiction-pw-5105-right"
WRONG = "fiction-pw-5105-wrong"
GHOST_PW = "fiction-pw-5105-ghost"
BROKEN_PW = "fiction-pw-5105-broken"
LONG_PW = "fiction-pw-5105-long-" + "x" * 59   # 80 bytes
MULTI_PW = "\u00e9" * 40                        # 40 characters, 80 bytes
_OIDC = ("SPINE_OIDC_ISSUER", "SPINE_OIDC_CLIENT_ID",
         "SPINE_OIDC_CLIENT_SECRET", "SPINE_OIDC_REQUIRED")
#: As loud as the server goes: every statement, every duration, every
#: parameter whole, and the parameters of a failing statement too.
_LOUDEST = (("log_statement", "all"), ("log_min_duration_statement", "0"),
            ("log_parameter_max_length", "-1"),
            ("log_parameter_max_length_on_error", "-1"))


def _server_log() -> str:
    r = subprocess.run(["docker", "logs", db_util.CONTAINER],
                       capture_output=True, timeout=60)
    return (r.stdout + r.stderr).decode("utf-8", errors="replace")


class LoginNeverLogsThePasswordTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        for name in _OIDC:      # the T0 posture: the password door is open
            os.environ.pop(name, None)
        seat = ("INSERT INTO spine.operators (tenant_id, handle, display_name,"
                " password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))")
        with psycopg.connect(db_util.DSN, autocommit=True) as conn, \
                conn.cursor() as cur:
            cur.execute(seat, (db_util.TENANT, SEAT, "Fiction Seat", PW))
            cur.execute(seat, (db_util.TENANT, LONG, "Fiction Long", LONG_PW))
            cur.execute(seat, (db_util.TENANT, MULTI, "Fiction Multi",
                               MULTI_PW))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name,"
                " password_hash) VALUES (%s, %s, %s, %s)",
                (db_util.TENANT, BROKEN, "Fiction Broken", "$2a$"))
            for name, value in _LOUDEST:
                cur.execute(f"ALTER SYSTEM SET {name} = '{value}'")
            cur.execute("SELECT pg_reload_conf()")
        want = [value for _name, value in _LOUDEST]
        for _ in range(100):
            with psycopg.connect(db_util.DSN) as conn:
                got = [conn.execute(f"SHOW {name}").fetchone()[0]
                       for name, _value in _LOUDEST]
            if got == want:
                break
            time.sleep(0.1)
        else:
            raise RuntimeError(f"server logging never rose: {got} != {want}")
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        # A 500 must read as a status here, not as a raised exception.
        cls.client = TestClient(app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()

    def _login(self, handle, password):
        return self.client.post(URL, json={"handle": handle,
                                           "password": password})

    def test_no_password_reaches_the_server_log_or_the_app_log(self):
        """F1 and F2, with the control that proves the log was live."""
        kept = []

        class _Keep(logging.Handler):
            def emit(self, record):
                kept.append(record.getMessage())

        root, keep = logging.getLogger(), _Keep(level=logging.DEBUG)
        level = root.level
        # F2 at the descriptors: fds 1 and 2 point at a temporary file for the
        # drive, so a print, a stream handler or a C library's write lands here.
        sink = tempfile.TemporaryFile()
        sys.stdout.flush()
        sys.stderr.flush()
        saved = (os.dup(1), os.dup(2))
        os.dup2(sink.fileno(), 1)
        os.dup2(sink.fileno(), 2)
        root.addHandler(keep)
        root.setLevel(logging.DEBUG)
        try:
            right = self._login(SEAT, PW)
            wrong = self._login(SEAT, WRONG)
            ghost = self._login(GHOST, GHOST_PW)
            for handle, password in ((BROKEN, BROKEN_PW), (LONG, LONG_PW),
                                     (MULTI, MULTI_PW)):
                self._login(handle, password)
        finally:
            root.removeHandler(keep)
            root.setLevel(level)
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(saved[0], 1)
            os.dup2(saved[1], 2)
            for fd in saved:
                os.close(fd)
        sink.seek(0)
        printed = sink.read().decode("utf-8", errors="replace")
        sink.close()
        self.assertEqual(
            (right.status_code, wrong.status_code, ghost.status_code),
            (200, 401, 401), "the login must still verify: right 200, "
                             "wrong 401, unknown handle 401")

        deadline = time.monotonic() + 15
        while True:
            log = _server_log()
            params = [ln for ln in log.splitlines() if "Parameters:" in ln]
            if (any(GHOST in ln for ln in params)
                    or time.monotonic() > deadline):
                break
            time.sleep(0.2)
        self.assertTrue(
            any(SEAT in ln for ln in params)
            and any(GHOST in ln for ln in params),
            "CONTROL FAILED: the handles bound beside the password never "
            "appeared in a `Parameters:` line, so this run cannot say the "
            "password was absent — only that nothing was logged")

        for which, secret in (("right", PW), ("wrong", WRONG),
                              ("unknown handle", GHOST_PW),
                              ("broken hash", BROKEN_PW),
                              ("past 72 bytes", LONG_PW),
                              ("multibyte past 72 bytes", MULTI_PW)):
            with self.subTest(password=which):
                leaked = [ln.replace(secret, "<redacted>")
                          for ln in log.splitlines() if secret in ln]
                self.assertEqual(
                    leaked, [],
                    "the login sent the password to the database and the "
                    "server logged it (the password is redacted here):\n"
                    + "\n".join(leaked))
                self.assertEqual(
                    sum(secret in m for m in kept), 0,
                    "the application's own log carried the password")
                self.assertEqual(
                    sum(secret in ln for ln in printed.splitlines()), 0,
                    "the process wrote the password to its stdout or stderr "
                    "(the lines are counted, never shown)")

    def test_a_broken_stored_hash_refuses_like_a_wrong_password(self):
        """F3: never a 500; the same flat sentence as any refusal."""
        broken = self._login(BROKEN, BROKEN_PW)
        wrong = self._login(SEAT, WRONG)
        self.assertEqual(broken.status_code, 401, broken.text)
        self.assertEqual(broken.json()["detail"], wrong.json()["detail"])

    def test_a_password_past_72_bytes_signs_in_as_pgcrypto_hashed_it(self):
        """F4: a seat pgcrypto made from an 80-byte password still signs in."""
        self.assertEqual(len(LONG_PW.encode()), 80)
        r = self._login(LONG, LONG_PW)
        self.assertEqual(r.status_code, 200, r.text)

    def test_a_multibyte_password_past_72_bytes_signs_in_as_pgcrypto_hashed_it(
            self):
        """F5: bcrypt's cut is 72 BYTES, as pgcrypto's was — never 72
        characters, which would make this 80-byte seat unreachable."""
        self.assertEqual((len(MULTI_PW), len(MULTI_PW.encode())), (40, 80))
        r = self._login(MULTI, MULTI_PW)
        self.assertEqual(r.status_code, 200, r.text)


if __name__ == "__main__":
    unittest.main()
