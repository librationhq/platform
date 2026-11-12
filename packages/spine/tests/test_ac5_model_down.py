"""AC-5 · MODEL-DOWN DEGRADATION — the gate-swept witness of the campaign.

The campaign is `evals/ac5_campaign.py` (a measurement, not a gate row; its
docstring carries the ratified row, the measurement, the onset rule, the
shape table and every ceiling). This module runs ONE short smoke of it —
one run, no warm-up, a 30-card preload; mode A three onset episodes of five
(refusal, 5xx, extreme latency), mode B one window (four open-breaker, one
half-open re-trip) — through the real machinery: the pinned database, the
API under uvicorn, the product's worker loop at `--interval 0` with the
fault double as its mind, the paced one-bar generator, the observer on
`read_queue`.

~~**THE FAILURE MODES, ENUMERATED BEFORE THE CODE, EACH WITH ITS WITNESS:**~~
— corrected 2026-10-12 (door 5090 A2): the order was not that. The engine's
first draft came first and arrived in one commit with these witnesses
(`12ba93369`); the pin witnesses and the rounding witness were written and
run red before their code, and the onset, loss, inversion, floor and
receipt-moment witnesses were written after the draft, their red shown by
sabotage (maker 5025's report, §5). **THE FAILURE MODES, EACH WITH ITS
WITNESS:**

* the pin leaks into every default database start, or the asked-for pin
  does not take — `ThePinnedBoxIsAsked`, `test_the_database_box_is_pinned`;
* the blackhole begins on a breaker that was not measured healthy (a
  pre-opened breaker standing in for onset) — `test_a_PREOPENED_breaker_*`;
* a receipt that never reaches the queue goes uncounted —
  `test_a_DROPPED_receipt_*`;
* a priority report listed below an older ordinary card goes uncounted —
  `test_a_REORDERED_queue_*`;
* a report over 5.0 s passes because the grade reads a percentile —
  `test_a_LATE_card_*`;
* the instrument measures from the wrong moment, or a planned shape never
  happens — `test_every_timed_submission_is_measured_from_its_sealed_receipt`;
* the record lacks a field law 2 names — `test_the_record_carries_law_two`;
* the record carries a number the person-data register reads as a
  telephone number, so it cannot be committed (measured on the first full
  record, 2026-10-11) — `TheRecordReadsAsNoPersonData`,
  `test_the_smoke_record_renders_without_a_phone_shape`.

**WHAT THIS MODULE ASSERTS OF THE PRODUCT: ~~zero silent loss, and nothing
else~~** — corrected 2026-10-12 (door 5090 A2), in full: zero silent loss
(`lost == []`); every timed submission admitted with a sealed receipt
(`disposition == "admitted"`, `unadmitted == []`); and every planned shape
leaving its own sealed cause (`realized == REALIZES[shape]`: refusal and
5xx `transport_error`, extreme latency and the half-open probe `timeout`,
the open breaker `breaker_open`), so a change to how the product records a
failure's cause can red it. The floor's maximum and its zero-inversion
clause are left to the full campaign, which writes its record to
`evidence/floors/ac5/` (the 2026-10-11 record is held out of this landing);
a gate witness that reds on a product finding the
founder has not ruled on would block every landing, so the smoke's own
verdict is computed, printed, and not asserted.

*Note, 2026-10-12 (doors 5089 A7 and 5090 A3):* `test_the_record_carries_law_two`
needs a git checkout, because the record's code SHA is read with
`git rev-parse HEAD`; in a tree with no HEAD it fails with a plain message
saying so. *And when AC5-FLOOR-1 lands* and mechanism 1 is cured, the reason
above no longer fits the floor's maximum: the smoke then begins asserting it.
No code changes for that now.
"""
import atexit
import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.pii import ALLOWED_PHONE, PHONE  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

_SRC = pathlib.Path(__file__).resolve().parents[3] / "evals" / "ac5_campaign.py"


def _load():
    """By path: `evals/` is not a package (`test_tranche_stop_law`'s reason)."""
    spec = importlib.util.spec_from_file_location("ac5_campaign", _SRC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = _load()


class ThePinnedBoxIsAsked(unittest.TestCase):
    """FAILURE MODE: the pin leaks into every default start (every gate
    container silently capped), or the asked-for pin is dropped."""

    def _argv(self, **kw):
        runs = []

        def fake_run(*args, **_):
            runs.append(args)
            return SimpleNamespace(returncode=0, stdout=b"fake\n", stderr=b"")
        # The fixture keeps a started container for the process's next class:
        # the double starts from none and puts that state back.
        with mock.patch.object(db_util, "_run", fake_run), \
                mock.patch.object(db_util, "MIGRATIONS", []), \
                mock.patch.object(db_util.time, "sleep", lambda s: None), \
                mock.patch.object(db_util, "_freeze", lambda digest: None), \
                mock.patch.object(db_util.atexit, "register", lambda f: f), \
                mock.patch.multiple(db_util, _started_id=None,
                                    _started_pid=None, _started_box=None,
                                    _frozen=None, _last_caller=None):
            db_util.start_db(**kw)
        return next(a for a in runs if a[:2] == ("docker", "run"))

    def test_the_default_start_carries_no_pin(self):
        argv = self._argv()
        self.assertNotIn("--cpus", argv)
        self.assertNotIn("--memory", argv)

    def test_limits_pass_two_cpus_and_eight_gib(self):
        argv = self._argv(limits=True)
        i = argv.index("--cpus")
        self.assertEqual(argv[i:i + 4], ("--cpus", "2", "--memory", "8g"))
        self.assertLess(i, argv.index(db_util.IMAGE),
                        "the pin must be a docker flag, not a postgres arg")

    def test_the_double_leaves_the_fixture_as_it_found_it(self):
        def seen():
            return ([getattr(db_util, n, None) for n in (
                "_started_id", "_started_pid", "_started_box", "_frozen",
                "_last_caller")], atexit._ncallbacks())
        before = seen()
        self._argv(limits=True)
        self.assertEqual(seen(), before)


class TheBoxIsNeverShared(unittest.TestCase):
    """FAILURE MODE: the fixture keeps a container for the process's next
    class, so a pinned start reuses an unpinned container, or a default start
    after a pinned one runs in the pinned container."""

    def _live(self):
        return subprocess.run(
            ("docker", "inspect", db_util.CONTAINER, "--format",
             "{{.Id}} {{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}"),
            capture_output=True, text=True).stdout.split()

    def test_a_container_is_reused_only_by_a_start_asking_its_box(self):
        pin, none = [str(2 * 10 ** 9), str(8 * 1024 ** 3)], ["0", "0"]
        self.addCleanup(db_util.stop_db)
        with mock.patch.object(db_util, "MIGRATIONS", db_util.MIGRATIONS[:1]):
            db_util.start_db()
            first = self._live()
            self.assertEqual(first[1:], none)
            db_util.start_db()
            self.assertEqual(self._live(), first, "a default start rebuilt")
            db_util.start_db(limits=True)
            self.assertEqual(self._live()[1:], pin,
                             "a pinned start reused an unpinned container")
            db_util.start_db()
            self.assertEqual(self._live()[1:], none,
                             "a default start ran in the pinned container")


def _phone_shapes(text: str) -> list:
    """What `test_fictional_register` would refuse in a committed record."""
    return [h for h in PHONE.findall(text.encode())
            if not ALLOWED_PHONE.search(h)]


class TheRecordReadsAsNoPersonData(unittest.TestCase):
    """FAILURE MODE, MEASURED: the first full record carried load averages
    with ten-digit fractions — bare runs the person-data register reads as
    telephone numbers — and could not be committed. The writer rounds every
    float it emits. The two floats below are load averages of that shape,
    BUILT from sixteenths so that no ten-digit run stands in this source."""

    def test_a_ten_digit_fraction_is_rounded_away(self):
        text = C.render({"loadavg": [4 + 1484 / 4096, 28 + 3348 / 4096]})
        self.assertEqual(_phone_shapes(text), [])
        self.assertIn("4.362305", text)


class TheSmokeCampaign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="ac5-smoke-")
        cls.camp = C.Campaign(C.SMOKE, pathlib.Path(cls.tmp.name), 0, 5025,
                              keep_pages=True)
        try:
            cls.camp.start()
            cls.record = cls.camp.run()
            cls.env = C.environment()
        except BaseException:
            cls.camp.stop()
            cls.tmp.cleanup()
            raise
        g = cls.record["grade"]
        print(f"\nAC-5 smoke (not asserted): {cls.record['verdict']} · "
              + " · ".join(f"{m} max {g[m]['max_s']:.3f}s p95 "
                           f"{g[m]['p95_s']:.3f}s {g[m]['reasons']}"
                           for m in g if g[m]["max_s"] is not None),
              file=sys.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.camp.stop()
        cls.tmp.cleanup()

    #: The onset witness's own episode, never part of the smoke's grade.
    REFUSED_EPISODE = 99

    # ── helpers over what the observer recorded ──
    def _timed(self):
        return [s for s in self.camp.subs if s["role"] == "timed"
                and s["episode"] != self.REFUSED_EPISODE]

    def _regrade(self, transform):
        """The campaign's grade with a QUEUE DOUBLE between the read and the
        observer: the same recorded pages, each passed through `transform`."""
        obs = C.Observation()
        for at, rows, total in self.camp.pages:
            obs.ingest(at, transform(at, list(rows)), total)
        return C.grade_mode(self._timed(), obs)

    def _clean(self):
        return self._regrade(lambda at, rows: rows)

    # ── the box ──
    def test_the_database_box_is_pinned(self):
        hc = self.record["database_host_config"]
        self.assertEqual((hc["cpus"], hc["memory_gib"]), (2, 8))
        live = subprocess.run(
            ("docker", "inspect", db_util.CONTAINER, "--format",
             "{{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}"),
            capture_output=True, text=True).stdout.split()
        self.assertEqual(live, [str(2 * 10 ** 9), str(8 * 1024 ** 3)])

    # ── the onset rule ──
    def test_a_PREOPENED_breaker_fails_the_onset_rule(self):
        before = len(self.camp.subs)
        with self.assertRaises(C.OnsetRuleViolation):
            self.camp.episode("refusal", C.ONSET_PER_EPISODE,
                              self.REFUSED_EPISODE, sabotage_preopen=True)
        posted = [s for s in self.camp.subs[before:] if s["role"] == "timed"]
        self.assertEqual(posted, [], "a timed submission was posted into an "
                         "onset the rule refused")
        for ep in self.record["episodes"]:
            with self.subTest(episode=ep["index"]):
                self.assertEqual(
                    ep["onset_gate"], {"closed": True,
                                       "samples": C.P.BREAKER["window"],
                                       "bad": 0,
                                       "window": C.P.BREAKER["window"]})

    # ── the detectors, each bitten through a queue double ──
    def test_a_DROPPED_receipt_reds_the_campaign(self):
        clean = self._clean()
        victim = next(s for s in self._timed()
                      if s["seq"] not in clean["lost"])
        got = self._regrade(lambda at, rows: [
            r for r in rows if r[0] != victim["card_id"]])
        self.assertIn(victim["seq"], got["lost"])
        # THE TOOTH IS THE DETECTOR'S OWN REASON, NOT THE VERDICT (door 5090
        # A1, 2026-10-12): while the floor stands RED the verdict is RED
        # whatever this detector does.
        self.assertEqual(len(got["lost"]), len(clean["lost"]) + 1)
        self.assertIn(f"{len(got['lost'])} receipt(s) never actionable "
                      "(loss)", got["reasons"])
        self.assertEqual(got["verdict"], "RED")

    def test_a_REORDERED_queue_reds_the_campaign(self):
        clean = self._clean()
        first = {r[0]: r for _, rows, _ in self.camp.pages for r in rows}
        prio = [s for s in self._timed()
                if s["priority"] in C.PRIORITY
                and s["seq"] not in clean["inverted"]]
        self.assertTrue(prio, "the seeded smoke holds no uninverted "
                        "priority card — this witness would be vacuous")
        victim = prio[0]
        created = first[victim["card_id"]][3]
        older = [cid for cid, r in first.items()
                 if r[2] == "normal" and r[3] < created]
        self.assertTrue(older, "no earlier ordinary card to reorder")

        def reorder(at, rows):
            ids = [r[0] for r in rows]
            if victim["card_id"] in ids and older[0] in ids:
                o = rows.pop(ids.index(older[0]))
                rows.insert(0, o)
            return rows
        got = self._regrade(reorder)
        self.assertIn(victim["seq"], got["inverted"])
        # The reason, not the verdict, is the tooth (door 5090 A1). The
        # reorder may invert more than the victim, so the count is the
        # detector's own.
        self.assertGreater(len(got["inverted"]), len(clean["inverted"]))
        self.assertIn(f"{len(got['inverted'])} priority card(s) listed below "
                      "an older ordinary card", got["reasons"])
        self.assertEqual(got["verdict"], "RED")

    def test_a_LATE_card_reds_the_campaign_whatever_the_p95(self):
        clean = self._clean()
        fast = {s["seq"]: s for s in clean["rows"]
                if s.get("latency_s") is not None
                and s["latency_s"] <= C.FLOOR_S}
        self.assertTrue(fast, "no card within the floor to delay")
        victim = next(iter(fast.values()))
        late = victim["received_at"] + timedelta(seconds=C.FLOOR_S + 0.25)
        got = self._regrade(lambda at, rows: rows if at >= late else [
            r for r in rows if r[0] != victim["card_id"]])
        self.assertIn(victim["seq"], got["over_floor"])
        self.assertGreater(got["max_s"], C.FLOOR_S)
        # The reason, not the verdict, is the tooth (door 5090 A1).
        self.assertEqual(len(got["over_floor"]), len(clean["over_floor"]) + 1)
        self.assertIn(f"{len(got['over_floor'])} over {C.FLOOR_S} s",
                      got["reasons"])
        self.assertEqual(got["verdict"], "RED")

    # ── the machinery ──
    def test_every_timed_submission_is_measured_from_its_sealed_receipt(self):
        planned = (sum(C.SMOKE["mode_a"].values())
                   + sum(C.SMOKE["mode_b"].values()))
        rows = [s for m in ("mode_a", "mode_b")
                for s in C.grade_mode(
                    [s for s in self._timed()
                     if s["mode"] == m[-1].upper()], self.camp.obs)["rows"]]
        self.assertEqual(len(rows), planned)
        for s in rows:
            with self.subTest(seq=s["seq"], shape=s["shape"]):
                self.assertEqual(s["disposition"], "admitted")
                self.assertIsNotNone(s["received_at"])
                # two independent clocks of one card: the observer cannot
                # see it actionable before the record says it landed
                self.assertGreaterEqual(s["latency_record_s"], 0)
                self.assertGreaterEqual(s["latency_s"],
                                        s["latency_record_s"])
                self.assertEqual(s["realized"], C.REALIZES[s["shape"]])
        for ep in self.record["episodes"]:
            for seq in ep["timed"]:
                s = next(r for r in rows if r["seq"] == seq)
                self.assertLess(ep["onset_at"], s["received_at"],
                                "a timed receipt predates its own onset")

    def test_the_smoke_record_renders_without_a_phone_shape(self):
        self.assertEqual(_phone_shapes(C.render(self.record)), [])
        self.assertEqual(_phone_shapes(C.render(self.env)), [])

    def test_zero_silent_loss(self):
        """THE PRODUCT: every receipt reaches the queue, actionable."""
        for mode in ("mode_a", "mode_b"):
            with self.subTest(mode=mode):
                self.assertEqual(self.record["grade"][mode]["lost"], [])
                self.assertEqual(self.record["grade"][mode]["unadmitted"], [])

    def test_the_record_carries_law_two(self):
        """Law 2: code SHA, schema/release ids, model + serving metadata,
        dependency versions, seeds, UTC bounds, environment, raw counts,
        failures, retries, latency histogram, artifact hashes."""
        env, run = self.env, self.record
        if not env["code_sha"]:
            # Doors 5089 A7 and 5090 A3 (2026-10-12): a plain failure, never
            # a skip — law two needs the code SHA, and this tree cannot give
            # one.
            self.fail("law two needs a git checkout: the record's code SHA is "
                      "read with `git rev-parse HEAD`, and this tree has no "
                      "HEAD (a `git archive` export, for instance)")
        self.assertRegex(env["code_sha"], r"^[0-9a-f]{40}$")
        self.assertTrue(env["schema"]["migrations_applied"])
        self.assertTrue(env["schema"]["releases"])
        self.assertEqual(env["model"]["model_id"], C.MODEL[0])
        for dep in ("python", "postgresql", "psycopg", "uvicorn"):
            self.assertTrue(env["dependencies"][dep], dep)
        self.assertIn("profile", env["settings"])
        self.assertTrue(env["artifact_hashes"])
        for key in ("utc_start", "utc_end", "counts", "harness_errors",
                    "worker", "retries", "database_host_config",
                    "host_at_start", "provider_calls"):
            self.assertIn(key, run)
        for mode in ("mode_a", "mode_b"):
            self.assertEqual(sum(run["grade"][mode]["histogram"].values()),
                             run["grade"][mode]["measured"])
        self.assertEqual(self.camp.seed, 5025)


if __name__ == "__main__":
    unittest.main()
