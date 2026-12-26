"""What the worker's beat log says when nothing happened, and when something did (issue #2000).

`_log_beat` promises one line only when something moved or failed. Reports made only of zeros counted as news, so
every idle beat printed its whole report. An idle beat now prints the elevated cards withheld from the work-order
organ, because founder ruling 75 says that count "is in every beat", and, when the terminal organ ran, its `resolved`
and `returned`, because `_terminal` says that a line without them "could not say whether the return leg ran at all"
(door 4525 A3); every other beat prints its full line.

Real beats through `run_forever(once=True)`, on PostgreSQL, as the application role `spine_app`.
"""
import copy
import json
import os
import shutil
import tempfile
import unittest

import psycopg

from packages.spine import worker
from packages.spine.notify.wires import PORT_VARIABLE, assemble_wires
from packages.spine.tests import db_util
from packages.spine.tests import wired_campus as wc
from packages.spine.tests.local_tsa import _generate_local_tsa

T1 = db_util.TENANT
#: All an idle beat may print: of a worker without a signer, whose terminal organ does not run, and of one with it.
IDLE = {"workorder": {"elevated_withheld": 0}}
IDLE_SIGNED = {"terminal": {"resolved": 0, "returned": 0}, **IDLE}


def _never(*_args, **_kw):
    raise AssertionError("an idle beat called the mind")


def _full_line(out):
    """What a beat with news prints, stated apart from the code: every report that is not empty and not only an
    organ's word that its seam is unconfigured, then the errors when there are any."""
    line = {k: v for k, v in out.items() if k != "errors" and v and not (type(v) is dict and list(v) == ["unconfigured"])}
    return {**line, "errors": out["errors"]} if out["errors"] else line


def _leaves(value, path=()):
    """Every place in a report that holds a value: a number, a word, or an empty list or dict."""
    if type(value) is dict and value:
        for key, inner in value.items():
            yield from _leaves(inner, (*path, key))
    else:
        yield path, value


class IdleBeatLog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cls.app_dsn = psycopg.conninfo.make_conninfo(db_util.DSN, options="-c role=spine_app")
        with psycopg.connect(cls.app_dsn) as conn:
            role = conn.execute("SELECT current_user").fetchone()[0]
        if role != "spine_app":
            raise AssertionError(f"the beats would run as {role}")
        tsa = tempfile.mkdtemp(prefix="libration-idle-beat-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        cls.sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls._beat()  # what the seeds left to fold is not an idle beat's
        cls.bare = cls._beat()
        wc.open_release(cls.conn)
        wc.set_roster(TestClient(app))
        cls._beat(**cls._seams())
        cls.wired = cls._beat(**cls._seams())

    @classmethod
    def _seams(cls, regime="after_hours"):
        """Every seam the worker has. The wire's port is never dialled: an idle beat sends nothing."""
        adapter, _ = assemble_wires({PORT_VARIABLE: "9"})
        mind = worker.Understanding(**{**dict.fromkeys(worker.Understanding._fields, _never),
                                       "taxonomy_release": "never-read"})
        return {"adapter": adapter, "understanding": mind, "sign": cls.sign, "trusted_ca_pem": cls.sign.pin,
                "window_at": lambda now: regime}

    @classmethod
    def _beat(cls, tenant_id=T1, **seams):
        """One beat of the worker's own loop: `(its report, the beat lines it logged)`."""
        with unittest.TestCase().assertLogs(worker.log, "INFO") as logs:
            worker.log.info("the capture is on")
            out = worker.run_forever(cls.app_dsn, tenant_id=tenant_id, once=True, **seams)
        return out, cls._read(logs)

    @staticmethod
    def _read(logs):
        return [json.loads(r.getMessage().removeprefix("beat: ")) for r in logs.records
                if r.getMessage().startswith("beat: {")]

    def _said(self, out):
        with self.assertLogs(worker.log, "INFO") as logs:
            worker.log.info("the capture is on")
            worker._log_beat(out)
        return self._read(logs)

    def _still_prints(self, out):
        self.assertEqual(self._said(out), [json.loads(json.dumps(_full_line(out)))])

    # ── nothing happened ─────────────────────────────────────────────────
    def test_an_idle_beat_of_an_UNCONFIGURED_worker_prints_only_the_ruled_count(self):
        out, lines = self.bare
        self.assertEqual(out["understanding"].keys(), {"unconfigured"}, out)
        self.assertEqual(lines, [IDLE])

    def test_an_idle_beat_of_a_CONFIGURED_worker_prints_the_ruled_count_and_the_terminals_two(self):
        for regime in ("after_hours", "business_hours"):
            with self.subTest(regime):
                out, lines = self._beat(**self._seams(regime))
                self.assertEqual([k for k, v in out.items() if type(v) is dict and "unconfigured" in v], [], out)
                self.assertEqual(lines, [IDLE_SIGNED])

    def test_an_idle_line_says_that_the_terminal_and_its_return_leg_ran(self):
        """The first review's two cases: with only a signer the line carries what the terminal organ reported, and it
        differs from the line of a worker without one, which can close no case."""
        out, [signs] = self._beat(sign=self.sign, trusted_ca_pem=self.sign.pin)
        self.assertEqual(out["terminal"], {"resolved": 0, "returned": 0, "held": []})
        said = signs.get("terminal", {})
        self.assertEqual((said.get("resolved"), said.get("returned")), (0, 0), signs)
        out, [bare] = self.bare
        self.assertEqual(out["terminal"].keys(), {"unconfigured"}, out)
        self.assertNotEqual(signs, bare, "no idle line shows that this worker can seal no proof")

    # ── something did: the full line, unchanged ──────────────────────────
    def test_ANY_value_an_idle_report_does_not_hold_prints_the_full_line(self):
        """Every number, word, list and dict of both idle reports in turn, at every depth, holds something. The
        emergency handoff's `pages.unconfigured` is among them: an INTEGER count of pages nobody was sent."""
        seen = set()
        for idle, _ in (self.bare, self.wired):
            for path, value in _leaves(idle):
                if path == ("errors",) or len(path) > 1 and list(idle[path[0]]) == ["unconfigured"]:
                    continue
                out = copy.deepcopy(idle)
                at = out
                for key in path[:-1]:
                    at = at[key]
                at[path[-1]] = {int: 1, str: "another word", list: ["x"], dict: {"x": 1}}[type(value)]
                with self.subTest(".".join(path)):
                    self._still_prints(out)
                seen.add(path)
        for path in (("lifecycle", "expired"), ("emergency_handoff", "pages", "unconfigured"),
                     ("emergency_handoff", "held", "cap"), ("workorder", "elevated_withheld"),
                     ("workorder", "failures"), ("terminal", "held"), ("chain", "anchoring")):
            self.assertIn(path, seen)

    def test_an_ERROR_prints_the_full_line(self):
        out = copy.deepcopy(self.bare[0])
        out["errors"]["last_beat"] = "OperationalError: fictional"
        self._still_prints(out)

    def test_a_key_only_a_busy_beat_carries_prints_the_full_line(self):
        for organ, news in ((None, {"serious_event_expired": 1}), (None, {"stopped_before": ["chain"]}),
                            ("page_delivery", {"enclosure": "not_fictional"}),
                            ("page_delivery", {"frozen": "campus", "held": 0}),
                            ("workorder", {"suspended_by_serious_event_mode": "a-mode"}),
                            ("page", {"harm_risk_roster_unconfigured": True})):
            with self.subTest(news):
                out = copy.deepcopy(self.wired[0])
                (out if organ is None else out[organ]).update(news)
                self._still_prints(out)

    def test_a_campus_with_NO_ONCALL_CONTACT_still_says_so_on_every_beat(self):
        """`paging.py`: "the beat log naming the gap every beat is the debt staying visible"."""
        out = copy.deepcopy(self.wired[0])
        out["page"]["unconfigured"] = "oncall_contact"
        self._still_prints(out)

    def test_a_WITHHELD_elevated_card_prints_the_full_line_on_every_beat(self):
        """Ruling 75, on a real card: at `(active, owner_assigned)` with an elevated report."""
        campus = "00000000-0000-4000-8000-00000000d1e5"
        with psycopg.connect(db_util.DSN) as conn:
            conn.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) VALUES "
                         "(%s, 'idle-beat-campus', 'Idle Beat Campus', true)", (campus,))
            conn.execute("SELECT set_config('app.tenant_id',%s,true)", (campus,))
            card = conn.execute("INSERT INTO spine.cards (tenant_id, base, resolve) VALUES "
                                "(%s, 'active', 'owner_assigned') RETURNING card_id", (campus,)).fetchone()[0]
            conn.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) VALUES (%s, %s, 'member_web', "
                "'idle.beat@example.edu', 'unverified', 'elevated', 'a fictional report', '{}', 'normal')",
                (campus, card))
        for _ in range(2):
            out, lines = self._beat(campus)
            self.assertEqual(out["workorder"]["elevated_withheld"], 1, out)
            self.assertEqual(lines, [json.loads(json.dumps(_full_line(out)))])


if __name__ == "__main__":
    unittest.main()
