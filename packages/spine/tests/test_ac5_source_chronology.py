"""Enumerate small source histories and adversarially verify tools/ac5_chronology.py."""
from __future__ import annotations

import copy
from dataclasses import asdict, replace
import itertools
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from tools import ac5_chronology as chronology, ac5_qualification as qualification


def _make_valid_run(run_id: str = "fictional-chronology-0", count: int = 4, *, base_ns: int = 1_000) -> tuple[
    chronology.ChronologyRun, dict[str, qualification.Fixture]
]:
    plan = qualification.fixtures()[:count]
    planned = {fixture.key: fixture for fixture in plan}
    observations = []
    cursor = base_ns
    for idx, fixture in enumerate(plan):
        req = "native_refusal" if fixture.group == "model_refusal" else "outage"
        receipt = f"{run_id}-receipt-{idx}"
        ev = (req, f"{run_id}-ev-{idx}")
        arrival = cursor
        poll_at = cursor + 10
        visible = cursor + 20
        after_at = cursor + 30
        finished = cursor + 40
        cursor = finished + 10
        poll = chronology.PollPage(
            at_ns=poll_at,
            page=(),
            evidence=(("pending", None), ("pending", None)),
            prior_sources={},
        )
        observations.append(chronology.ChronologyObservation(
            fixture_key=fixture.key,
            intake_id=receipt,
            arrival_ns=arrival,
            visible_ns=visible,
            finished_ns=finished,
            polling_pages=(poll,),
            observed_queue=(receipt,),
            landing_evidence=(("pending", None), ev),
            prior_sources={},
            assigned_evidence=ev,
            final_evidence=ev,
            after_pass=((receipt, 3),),
            after_ns=after_at,
            after_evidence=(ev, ev),
            after_prior_sources={},
        ))
    return chronology.ChronologyRun(run_id, tuple(observations)), planned


class SourceChronology(unittest.TestCase):
    def test_public_cli_distinguishes_an_assigned_event_from_an_unrelated_outage(self):
        runs = [_make_valid_run(f"fictional-chronology-{i}", count=4, base_ns=(i + 1) * 10_000)[0] for i in range(3)]
        payload = {"runs": [asdict(run) for run in runs]}
        row = payload["runs"][0]["observations"][0]
        row["assigned_evidence"] = ["outage", "fictional-separate-assigned-u1"]

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fictional.json"
            path.write_text(json.dumps(payload), encoding="utf-8")

            def cli(selection=row["fixture_key"]):
                result = subprocess.run(
                    [sys.executable, chronology.__file__, "--observations", str(path),
                     "--source-chronology", selection],
                    capture_output=True, text=True,
                )
                parsed = json.loads(result.stdout) if result.stdout.strip() else None
                return result, parsed

            result, report = cli()
            self.assertEqual(result.returncode, 0, result.stderr or (report["failures"][:1] if report else ""))
            self.assertEqual(report["queue_order"], "unevaluated")
            self.assertEqual(report["approved_host_performance"], "unevaluated")
            pages = report["source_chronology"][0]["pages"]
            landing = next(p for p in pages if p["fixture"] == row["fixture_key"] and p["phase"] == "landing")
            after = next(p for p in pages if p["fixture"] == row["fixture_key"] and p["phase"] == "after")
            self.assertEqual(landing["maximum"], "outage")
            self.assertFalse(landing["assigned_proven"])
            self.assertTrue(after["assigned_proven"])

            # Missing assigned evidence fails closed with exit 1.
            row["assigned_evidence"] = None
            path.write_text(json.dumps(payload), encoding="utf-8")
            result, report = cli()
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any("missing assigned committed outage" in f for f in report["failures"]))

            # Unknown fixture selection fails closed with exit 2.
            result_unknown, _ = cli(selection="not-a-real-fixture")
            self.assertEqual(result_unknown.returncode, 2)

            # Non-standard JSON NaN/Infinity and empty runs list exit 2 cleanly.
            for label, bad_text in (
                ("nan", '{"runs": [{"run_id": "r1", "observations": [{"arrival_ns": NaN}]}]}'),
                ("empty_runs", '{"runs": []}'),
                ("bad_json", "{not valid json"),
                ("bad_poll_entry", json.dumps({"runs": [{"run_id": "r1", "observations": [{"polling_pages": [123]}]}]})),
            ):
                with self.subTest(bad_cli=label):
                    bad_p = Path(tmp) / f"{label}.json"
                    bad_p.write_text(bad_text, encoding="utf-8")
                    res = subprocess.run(
                        [sys.executable, chronology.__file__, "--observations", str(bad_p)],
                        capture_output=True, text=True,
                    )
                    self.assertEqual(res.returncode, 2, f"{label}: out={res.stdout!r} err={res.stderr!r}")

            # Duplicate run_id across runs (case-insensitive) exits 1 and marks summary incomplete.
            dup_run, _ = _make_valid_run("FICTIONAL-CHRONOLOGY-0", count=2, base_ns=90_000)
            valid_run, _ = _make_valid_run("fictional-chronology-0", count=2, base_ns=1_000)
            dup_path = Path(tmp) / "dup_runs.json"
            dup_path.write_text(json.dumps({"runs": [asdict(valid_run), asdict(dup_run)]}), encoding="utf-8")
            res_dup = subprocess.run(
                [sys.executable, chronology.__file__, "--observations", str(dup_path)],
                capture_output=True, text=True,
            )
            self.assertEqual(res_dup.returncode, 1)
            dup_report = json.loads(res_dup.stdout)
            self.assertTrue(any("duplicate run_id" in f for f in dup_report["failures"]))
            self.assertEqual(dup_report["source_chronology"][1]["status"], "incomplete or inconsistent")

            # Duplicate run_id with distinct receipts/events STILL marks second run summary incomplete.
            distinct_obs_run = replace(
                _make_valid_run("fictional-distinct-body", count=2, base_ns=90_000)[0],
                run_id="FICTIONAL-CHRONOLOGY-0",
            )
            dup_distinct_path = Path(tmp) / "dup_runs_distinct.json"
            dup_distinct_path.write_text(
                json.dumps({"runs": [asdict(valid_run), asdict(distinct_obs_run)]}), encoding="utf-8",
            )
            res_dup2 = subprocess.run(
                [sys.executable, chronology.__file__, "--observations", str(dup_distinct_path)],
                capture_output=True, text=True,
            )
            self.assertEqual(res_dup2.returncode, 1)
            dup2_report = json.loads(res_dup2.stdout)
            self.assertEqual(dup2_report["source_chronology"][1]["status"], "incomplete or inconsistent")

            # Unhashable JSON intake_id (list / dict) with explicit --source-chronology never crashes CLI.
            for bad_label, bad_id in (("list_intake_id", ["unhashable"]), ("dict_intake_id", {"k": "v"})):
                with self.subTest(unhashable_cli=bad_label):
                    bad_payload = {"runs": [asdict(valid_run)]}
                    bad_payload["runs"][0]["observations"][0]["intake_id"] = bad_id
                    bad_p = Path(tmp) / f"{bad_label}.json"
                    bad_p.write_text(json.dumps(bad_payload), encoding="utf-8")
                    res_u = subprocess.run(
                        [sys.executable, chronology.__file__, "--observations", str(bad_p),
                         "--source-chronology", valid_run.observations[0].fixture_key],
                        capture_output=True, text=True,
                    )
                    self.assertEqual(res_u.returncode, 1, res_u.stderr)
                    self.assertNotIn("Traceback", res_u.stderr)
                    u_report = json.loads(res_u.stdout)
                    self.assertEqual(u_report["source_chronology"][0]["status"], "incomplete or inconsistent")
                    self.assertEqual(u_report["source_chronology"][0]["pages"], [])

            # Cloned run under two distinct run_ids (cross-run replay) exits 1.
            cloned = replace(valid_run, run_id="fictional-chronology-cloned")
            clone_path = Path(tmp) / "cloned.json"
            clone_path.write_text(json.dumps({"runs": [asdict(valid_run), asdict(cloned)]}), encoding="utf-8")
            res_clone = subprocess.run(
                [sys.executable, chronology.__file__, "--observations", str(clone_path)],
                capture_output=True, text=True,
            )
            self.assertEqual(res_clone.returncode, 1)
            clone_report = json.loads(res_clone.stdout)
            self.assertTrue(any("replayed intake receipt across runs" in f for f in clone_report["failures"]))
            self.assertEqual(clone_report["source_chronology"][1]["status"], "incomplete or inconsistent")

            # Cross-run event ID reuse (case-variant) with distinct intake_ids exits 1.
            run_b, _ = _make_valid_run("fictional-chronology-b", count=2, base_ns=90_000)
            ev0_upper = (valid_run.observations[0].assigned_evidence[0], valid_run.observations[0].assigned_evidence[1].upper())
            reused_ev_run = replace(
                run_b,
                observations=(
                    replace(
                        run_b.observations[0],
                        landing_evidence=(("pending", None), ev0_upper),
                        assigned_evidence=ev0_upper,
                        final_evidence=ev0_upper,
                        after_evidence=(ev0_upper, ev0_upper),
                    ),
                    run_b.observations[1],
                ),
            )
            reused_ev_path = Path(tmp) / "reused_ev.json"
            reused_ev_path.write_text(
                json.dumps({"runs": [asdict(valid_run), asdict(reused_ev_run)]}), encoding="utf-8",
            )
            res_rev = subprocess.run(
                [sys.executable, chronology.__file__, "--observations", str(reused_ev_path)],
                capture_output=True, text=True,
            )
            self.assertEqual(res_rev.returncode, 1)
            self.assertTrue(any("reused for different receipts" in f for f in json.loads(res_rev.stdout)["failures"]))

            # Cross-run future receipt placed on run_0's observed_queue exits 1.
            future_on_r0 = replace(
                valid_run,
                observations=(
                    replace(
                        valid_run.observations[0],
                        observed_queue=(*valid_run.observations[0].observed_queue, run_b.observations[0].intake_id),
                    ),
                    valid_run.observations[1],
                ),
            )
            cross_fut_path = Path(tmp) / "cross_future.json"
            cross_fut_path.write_text(
                json.dumps({"runs": [asdict(future_on_r0), asdict(run_b)]}), encoding="utf-8",
            )
            res_cf = subprocess.run(
                [sys.executable, chronology.__file__, "--observations", str(cross_fut_path)],
                capture_output=True, text=True,
            )
            self.assertEqual(res_cf.returncode, 1)
            self.assertTrue(any("before its intake" in f for f in json.loads(res_cf.stdout)["failures"]))

            # CLI fails closed (exit 1) when missing_reads > 0 (status == "incomplete or inconsistent").
            missing_payload = {"runs": [asdict(valid_run)]}
            missing_payload["runs"][0]["observations"][0]["landing_evidence"] = [None, None]
            miss_path = Path(tmp) / "missing_reads.json"
            miss_path.write_text(json.dumps(missing_payload), encoding="utf-8")
            res_miss = subprocess.run(
                [sys.executable, chronology.__file__, "--observations", str(miss_path)],
                capture_output=True, text=True,
            )
            self.assertEqual(res_miss.returncode, 1)
            miss_report = json.loads(res_miss.stdout)
            self.assertGreater(miss_report["source_chronology"][0]["missing_reads"], 0)
            self.assertEqual(miss_report["source_chronology"][0]["status"], "incomplete or inconsistent")

            # load_transcript() normalizes evidence fields to immutable tuples (never lists).
            loaded = chronology.load_transcript(path)
            obs0 = loaded[0].observations[0]
            self.assertIsInstance(obs0.landing_evidence, tuple)
            self.assertIsInstance(obs0.landing_evidence[0], tuple)
            self.assertIsInstance(obs0.final_evidence, tuple)
            self.assertIsInstance(obs0.after_evidence, tuple)
            self.assertIsInstance(obs0.polling_pages[0].evidence, tuple)

    def test_matches_enumerated_monotone_histories_for_two_public_gets(self):
        facts = (("pending", None), ("outage", "fictional-a"), ("outage", "fictional-b"),
                 ("native_refusal", "fictional-refusal"))
        levels = (0, 1, 1, 2)
        # Enumerate complete winners at before/GET/after twice. The effective source
        # only strengthens; a displaced immutable winner cannot return.
        histories = []
        for states in itertools.product(range(4), repeat=6):
            winners = [key for key, _ in itertools.groupby(states)]
            severity = [levels[key] for key in winners]
            if len(winners) == len(set(winners)) and severity == sorted(severity):
                histories.append(states)
        for reads in itertools.product((None, 0, 1, 2, 3), repeat=4):
            matching = [h for h in histories if all(v is None or h[p] == v
                                                    for v, p in zip(reads, (0, 2, 3, 5)))]
            brackets = [(i, *(facts[v] if v is not None else None for v in reads[i * 2:i * 2 + 2]))
                        for i in range(2)]
            pages, issues = chronology.receipt_bounds(brackets, facts[3], completed_after=2)
            with self.subTest(reads=reads):
                self.assertEqual(bool(issues), not matching)
                if matching:
                    for i, position in enumerate((1, 4)):
                        expected = {levels[h[position]] for h in matching}
                        self.assertEqual(set(range(pages[i].minimum, pages[i].maximum + 1)), expected)
                        self.assertEqual(pages[i].assigned_proven, 3 in reads[:i * 2 + 1])

    def test_an_immutable_source_identity_cannot_return_after_being_displaced(self):
        a, b = ("outage", "fictional-a"), ("outage", "fictional-b")
        _, problems = chronology.receipt_bounds([(0, a, b), (1, None, a)], b, completed_after=2)
        self.assertTrue(any("independent source records disagree" in f for f in problems))
        # Case-variant displaced event returning is also rejected.
        a_upper = ("outage", "FICTIONAL-A")
        _, problems_ci = chronology.receipt_bounds([(0, a, b), (1, None, a_upper)], b, completed_after=2)
        self.assertTrue(any("independent source records disagree" in f for f in problems_ci))
        # Same event ID changing kind (exact or case-variant) is rejected.
        for changed_kind in (("native_refusal", "fictional-a"), ("native_refusal", "FICTIONAL-A")):
            with self.subTest(changed_kind=changed_kind):
                _, problems_kind = chronology.receipt_bounds(
                    [(0, a, changed_kind)], changed_kind, completed_after=1,
                )
                self.assertTrue(any("independent source records disagree" in f for f in problems_kind))

    def test_fact_and_receipt_bounds_adversarial_type_and_boundary_hardening(self):
        # fact() strict validation (rejects wrong types, padded whitespace, unhashable, invalid kinds).
        self.assertEqual(chronology.fact(["pending", None]), ("pending", None))
        self.assertEqual(chronology.fact(["outage", "ev-1"]), ("outage", "ev-1"))
        for bad in (
            None, "outage", ("outage",), ("outage", "ev-1", "extra"),
            ("pending", "ev-1"), ("outage", None), ("outage", ""), ("outage", "   "),
            ("outage", " ev-1"), ("outage", "ev-1 "), ("unknown", "ev-1"),
            ([], "ev-1"), ("outage", []), (123, "ev-1"), ("native_refusal", True),
        ):
            with self.subTest(bad_fact=bad):
                self.assertIsNone(chronology.fact(bad))

        # receipt_bounds() handles JSON lists and generator inputs identically.
        gen_reads = (item for item in [(0, ["pending", None], ["outage", "ev-1"])])
        pages, problems = chronology.receipt_bounds(gen_reads, ["outage", "ev-1"], completed_after=1)
        self.assertEqual(problems, [])
        self.assertEqual(pages[0], chronology.Bounds(0, 1, False, False))

        # Invalid reads / assigned / completed_after / duplicate or unhashable keys fail closed without raising.
        a = ("outage", "ev-a")
        for label, reads, assigned, comp in (
            ("str_reads", "not-reads", a, 0),
            ("dict_reads", {"a": 1}, a, 0),
            ("set_reads", {(0, a, a)}, a, 1),
            ("frozenset_reads", frozenset({(0, a, a)}), a, 1),
            ("bytearray_reads", bytearray(b"abc"), a, 0),
            ("memoryview_reads", memoryview(b"abc"), a, 0),
            ("int_reads", 42, a, 0),
            ("invalid_assigned", [(0, a, a)], ("bad", "x"), 1),
            ("pending_assigned", [(0, a, a)], ("pending", None), 1),
            ("bool_completed_after", [(0, a, a)], a, True),
            ("neg_completed_after", [(0, a, a)], a, -1),
            ("oob_completed_after", [(0, a, a)], a, 5),
            ("duplicate_page_key", [(0, a, a), (0, a, a)], a, 2),
            ("unhashable_page_key", [([], a, a)], a, 1),
            ("malformed_entry", [(0, a)], a, 1),
            ("invalid_before_item", [(0, ("bad", "x"), a)], a, 1),
            ("downward_severity", [(0, ("native_refusal", "r1"), ("outage", "o1"))], ("native_refusal", "r1"), 1),
        ):
            with self.subTest(case=label):
                bad_pages, bad_problems = chronology.receipt_bounds(reads, assigned, completed_after=comp)
                self.assertTrue(bad_problems, f"{label} should report problems")
                for b in bad_pages.values():
                    self.assertEqual((b.minimum, b.maximum, b.assigned_proven), (0, 2, False))

    def test_resolve_adversarial_times_types_reuse_duplicates_and_non_mutation(self):
        run, planned = _make_valid_run("fictional-adv", count=4)
        snapshot_run = copy.deepcopy(run)
        snapshot_planned = copy.deepcopy(planned)
        clean = chronology.resolve(run, planned)
        self.assertEqual(clean.failures, [])
        self.assertEqual(clean.summary(run, "*")["status"], "partially determined")
        # Caller inputs are never mutated.
        self.assertEqual(run, snapshot_run)
        self.assertEqual(planned, snapshot_planned)

        # Invalid top-level inputs fail closed cleanly.
        self.assertTrue(chronology.resolve(None, planned).failures)
        self.assertTrue(chronology.resolve(replace(run, run_id="  padded "), planned).failures)
        self.assertTrue(chronology.resolve(replace(run, observations=()), planned).failures)
        self.assertTrue(chronology.resolve(run, "not-a-dict").failures)

        r0, r1, r2, r3 = run.observations
        adversarial_runs = {
            "unknown_fixture": replace(run, observations=(replace(r0, fixture_key="unknown-999"), r1, r2, r3)),
            "unhashable_fixture": replace(run, observations=(replace(r0, fixture_key=[]), r1, r2, r3)),
            "repeated_fixture": replace(run, observations=(r0, replace(r1, fixture_key=r0.fixture_key), r2, r3)),
            "whitespace_intake": replace(run, observations=(replace(r0, intake_id=" " + r0.intake_id), r1, r2, r3)),
            "case_dup_intake": replace(run, observations=(r0, replace(r1, intake_id=r0.intake_id.upper()), r2, r3)),
            "bool_arrival_ns": replace(run, observations=(replace(r0, arrival_ns=True), r1, r2, r3)),
            "nan_visible_ns": replace(run, observations=(replace(r0, visible_ns=float("nan")), r1, r2, r3)),
            "inf_finished_ns": replace(run, observations=(replace(r0, finished_ns=float("inf")), r1, r2, r3)),
            "reversed_times": replace(run, observations=(replace(r0, visible_ns=r0.arrival_ns - 1), r1, r2, r3)),
            "overlapping_window": replace(run, observations=(r0, replace(r1, arrival_ns=r0.finished_ns - 1), r2, r3)),
            "missing_polling_pages": replace(run, observations=(replace(r0, polling_pages=None), r1, r2, r3)),
            "str_polling_pages": replace(run, observations=(replace(r0, polling_pages="bad"), r1, r2, r3)),
            "malformed_poll_entry": replace(run, observations=(replace(r0, polling_pages=(None,)), r1, r2, r3)),
            "poll_time_bool": replace(run, observations=(
                replace(r0, polling_pages=(replace(r0.polling_pages[0], at_ns=True),)), r1, r2, r3,
            )),
            "poll_early_does_not_relax_last": replace(run, observations=(
                replace(r0, polling_pages=(
                    replace(r0.polling_pages[0], at_ns=r0.arrival_ns - 50),
                    replace(r0.polling_pages[0], at_ns=r0.arrival_ns - 10),
                )), r1, r2, r3,
            )),
            "bool_rank_in_page": replace(run, observations=(
                replace(r0, after_pass=((r0.intake_id, True),)), r1, r2, r3,
            )),
            "dup_receipt_in_after_page": replace(run, observations=(
                replace(r0, after_pass=((r0.intake_id, 3), (r0.intake_id.upper(), 3))), r1, r2, r3,
            )),
            "dup_receipt_in_observed_queue": replace(run, observations=(
                replace(r0, observed_queue=(r0.intake_id, r0.intake_id.upper())), r1, r2, r3,
            )),
            "non_dict_prior_sources": replace(run, observations=(replace(r0, prior_sources=["bad"]), r1, r2, r3)),
            "after_evidence_without_after_pass": replace(run, observations=(
                replace(r0, after_pass=None, after_ns=r0.visible_ns), r1, r2, r3,
            )),
            "reused_event_id_across_receipts": replace(run, observations=(
                r0,
                replace(r1, assigned_evidence=r0.assigned_evidence, final_evidence=r0.assigned_evidence,
                        landing_evidence=(("pending", None), r0.assigned_evidence),
                        after_evidence=(r0.assigned_evidence, r0.assigned_evidence)),
                r2, r3,
            )),
            "case_variant_reused_event_id_across_receipts": replace(run, observations=(
                r0,
                replace(
                    r1,
                    assigned_evidence=(r0.assigned_evidence[0], r0.assigned_evidence[1].upper()),
                    final_evidence=(r0.assigned_evidence[0], r0.assigned_evidence[1].upper()),
                    landing_evidence=(("pending", None), (r0.assigned_evidence[0], r0.assigned_evidence[1].upper())),
                    after_evidence=((r0.assigned_evidence[0], r0.assigned_evidence[1].upper()),) * 2,
                ),
                r2, r3,
            )),
            "prior_sources_absent_from_page_regression": replace(run, observations=(
                r0, replace(r1, prior_sources={r0.intake_id: ("pending", None)}), r2, r3,
            )),
            "prior_sources_corrupt_value": replace(run, observations=(
                r0, replace(r1, prior_sources={r0.intake_id: "TOTAL_GARBAGE"}), r2, r3,
            )),
            "prior_sources_case_variant_key_on_page": replace(run, observations=(
                r0,
                replace(
                    r1,
                    observed_queue=(r0.intake_id, r1.intake_id),
                    prior_sources={r0.intake_id.upper(): ("pending", None)},
                ),
                r2, r3,
            )),
            "prior_sources_backlog_reuses_campaign_event": replace(run, observations=(
                r0,
                replace(
                    r1,
                    observed_queue=("fictional-backlog", r1.intake_id),
                    prior_sources={"fictional-backlog": (r0.assigned_evidence, r0.assigned_evidence)},
                ),
                r2, r3,
            )),
            "prior_sources_self_key": replace(run, observations=(
                r0, replace(r1, prior_sources={r1.intake_id: r1.assigned_evidence}), r2, r3,
            )),
            "prior_sources_case_duplicate_keys": replace(run, observations=(
                r0,
                replace(
                    r1,
                    observed_queue=(r0.intake_id, r1.intake_id),
                    prior_sources={r0.intake_id: r0.assigned_evidence, r0.intake_id.upper(): ("pending", None)},
                ),
                r2, r3,
            )),
        }
        for label, bad_run in adversarial_runs.items():
            with self.subTest(adversarial=label):
                res = chronology.resolve(bad_run, planned)
                self.assertTrue(res.failures, f"{label} must fail closed")
                self.assertEqual(res.summary(bad_run, "*")["status"], "incomplete or inconsistent")

        # model_refusal fixture requires native_refusal (rejects outage assigned_evidence).
        refusal_fixture = next(f for f in qualification.fixtures() if f.group == "model_refusal")
        refusal_planned = {refusal_fixture.key: refusal_fixture}
        refusal_obs = replace(r0, fixture_key=refusal_fixture.key)
        refusal_res = chronology.resolve(chronology.ChronologyRun("fictional-refusal-check", (refusal_obs,)), refusal_planned)
        self.assertTrue(any("missing assigned committed native_refusal" in f for f in refusal_res.failures))

        # Missing read on a pinned native_refusal page must NOT report status="determined".
        nr = ("native_refusal", "fictional-nr-only")
        nr_obs = replace(
            r0,
            fixture_key=refusal_fixture.key,
            polling_pages=(),
            landing_evidence=(nr, None),
            assigned_evidence=nr,
            final_evidence=nr,
            after_pass=None,
            after_ns=None,
            after_evidence=None,
            after_prior_sources=None,
        )
        nr_run = chronology.ChronologyRun("fictional-missing-read", (nr_obs,))
        nr_res = chronology.resolve(nr_run, refusal_planned)
        nr_summary = nr_res.summary(nr_run, refusal_fixture.key)
        self.assertEqual(nr_summary["missing_reads"], 1)
        self.assertEqual(nr_summary["status"], "incomplete or inconsistent")

    def test_prior_sources_require_a_two_read_bracket(self):
        run, planned = _make_valid_run("fictional-bracket-req", count=2)
        earlier, later = run.observations
        outage = earlier.assigned_evidence
        later_refusal = ("native_refusal", "fictional-bracket-req-refusal")
        outage_level = chronology.CONDITIONS.index("outage")
        refusal_level = chronology.CONDITIONS.index("native_refusal")

        # True two-read bracket across a strengthening change is accepted and left open.
        bracketed = replace(
            run,
            observations=(
                earlier,
                replace(
                    later,
                    observed_queue=(earlier.intake_id, later.intake_id),
                    prior_sources={earlier.intake_id: (outage, later_refusal)},
                ),
            ),
        )
        ok_res = chronology.resolve(bracketed, planned)
        self.assertEqual(ok_res.failures, [])
        ok_bound = ok_res.by_receipt[earlier.intake_id][(1, "landing")]
        self.assertEqual((ok_bound.minimum, ok_bound.maximum, ok_bound.missing_read), (outage_level, refusal_level, False))

        # Single un-sided reads on poll, landing, or after pages fail closed without falsely narrowing the bound.
        for label, bad_later in (
            (
                "landing_single_outage",
                replace(
                    later,
                    observed_queue=(earlier.intake_id, later.intake_id),
                    prior_sources={earlier.intake_id: outage},
                    after_pass=((earlier.intake_id, 1), (later.intake_id, 3)),
                    after_prior_sources={earlier.intake_id: (later_refusal, later_refusal)},
                ),
            ),
            (
                "landing_single_refusal",
                replace(
                    later,
                    observed_queue=(earlier.intake_id, later.intake_id),
                    prior_sources={earlier.intake_id: later_refusal},
                ),
            ),
            (
                "poll_single_refusal",
                replace(
                    later,
                    polling_pages=(
                        replace(
                            later.polling_pages[0],
                            page=((earlier.intake_id, 1),),
                            prior_sources={earlier.intake_id: later_refusal},
                        ),
                    ),
                ),
            ),
            (
                "after_single_refusal",
                replace(
                    later,
                    after_pass=((earlier.intake_id, 1), (later.intake_id, 3)),
                    after_prior_sources={earlier.intake_id: later_refusal},
                ),
            ),
        ):
            with self.subTest(single_read=label):
                bad_run = replace(run, observations=(earlier, bad_later))
                res = chronology.resolve(bad_run, planned)
                self.assertTrue(
                    any("single source read cannot bracket" in f for f in res.failures),
                    res.failures,
                )
                summary = res.summary(bad_run, earlier.fixture_key)
                self.assertEqual(summary["status"], "incomplete or inconsistent")
                self.assertGreater(summary["missing_reads"], 0)
                phase = 0 if label.startswith("poll_") else ("after" if label.startswith("after_") else "landing")
                b = res.by_receipt[earlier.intake_id][(1, phase)]
                self.assertEqual((b.minimum, b.maximum, b.missing_read), (outage_level, refusal_level, True))

        # Explicit half-brackets keep the missing side open and mark missing_read=True.
        for label, half in (("before_only", (outage, None)), ("after_only", (None, later_refusal))):
            with self.subTest(half_bracket=label):
                half_run = replace(
                    run,
                    observations=(
                        earlier,
                        replace(
                            later,
                            observed_queue=(earlier.intake_id, later.intake_id),
                            prior_sources={earlier.intake_id: half},
                        ),
                    ),
                )
                res = chronology.resolve(half_run, planned)
                self.assertEqual(res.failures, [])
                b = res.by_receipt[earlier.intake_id][(1, "landing")]
                self.assertEqual((b.minimum, b.maximum, b.missing_read), (outage_level, refusal_level, True))
                self.assertEqual(res.summary(half_run, earlier.fixture_key)["status"], "incomplete or inconsistent")

    def test_resolve_campaign_materializes_one_shot_iterators_and_rejects_invalid_sequences(self):
        run_a, planned = _make_valid_run("fictional-iter-a", count=2, base_ns=1_000)
        run_b, _ = _make_valid_run("fictional-iter-b", count=2, base_ns=50_000)

        # Empty tuple, list, and one-shot empty iterator behave identically.
        self.assertEqual(chronology.resolve_campaign((), planned), ([], []))
        self.assertEqual(chronology.resolve_campaign([], planned), ([], []))
        self.assertEqual(chronology.resolve_campaign(iter(()), planned), ([], []))
        self.assertEqual(chronology.resolve_campaign((r for r in ()), planned), ([], []))

        # Valid multi-run campaign via generator matches tuple/list exactly.
        expected_chronos, expected_failures = chronology.resolve_campaign((run_a, run_b), planned)
        self.assertEqual(expected_failures, [])
        self.assertEqual(len(expected_chronos), 2)
        for label, maker in (
            ("list", lambda: [run_a, run_b]),
            ("iter", lambda: iter((run_a, run_b))),
            ("generator", lambda: (r for r in (run_a, run_b))),
        ):
            with self.subTest(valid_runs=label):
                got_chronos, got_failures = chronology.resolve_campaign(maker(), planned)
                self.assertEqual(got_failures, expected_failures)
                self.assertEqual(got_chronos, expected_chronos)

        # Cross-run invariants still fire when runs arrive as a one-shot generator:
        # 1. Duplicate run_id across runs (case-insensitive)
        dup_id_b = replace(run_b, run_id=run_a.run_id.upper())
        dup_chronos, dup_failures = chronology.resolve_campaign((r for r in (run_a, dup_id_b)), planned)
        self.assertEqual(len(dup_chronos), 2)
        self.assertTrue(any("duplicate run_id" in f for f in dup_failures), dup_failures)

        # 2. Replayed intake receipt across runs
        replayed = replace(run_a, run_id="fictional-iter-replay")
        rep_chronos, rep_failures = chronology.resolve_campaign((r for r in (run_a, replayed)), planned)
        self.assertEqual(len(rep_chronos), 2)
        self.assertTrue(any("replayed intake receipt across runs" in f for f in rep_failures), rep_failures)

        # 3. Cross-run future receipt appearing on run_a's page (requires first pass over all runs!)
        future_a = replace(
            run_a,
            observations=(
                replace(
                    run_a.observations[0],
                    observed_queue=(*run_a.observations[0].observed_queue, run_b.observations[0].intake_id),
                ),
                run_a.observations[1],
            ),
        )
        fut_chronos, fut_failures = chronology.resolve_campaign((r for r in (future_a, run_b)), planned)
        self.assertEqual(len(fut_chronos), 2)
        self.assertTrue(any("before its intake" in f for f in fut_failures), fut_failures)

        # 4. Cross-run event ID reuse across distinct intake receipts
        ev0_upper = (run_a.observations[0].assigned_evidence[0], run_a.observations[0].assigned_evidence[1].upper())
        reused_ev_b = replace(
            run_b,
            observations=(
                replace(
                    run_b.observations[0],
                    landing_evidence=(("pending", None), ev0_upper),
                    assigned_evidence=ev0_upper,
                    final_evidence=ev0_upper,
                    after_evidence=(ev0_upper, ev0_upper),
                ),
                run_b.observations[1],
            ),
        )
        ev_chronos, ev_failures = chronology.resolve_campaign((r for r in (run_a, reused_ev_b)), planned)
        self.assertEqual(len(ev_chronos), 2)
        self.assertTrue(any("reused for different receipts" in f for f in ev_failures), ev_failures)

        # Non-iterables, strings, bytes, mappings, and unordered sets fail closed without crashing.
        for label, bad_runs in (
            ("none", None),
            ("int", 42),
            ("str", "abc"),
            ("bytes", b"abc"),
            ("bytearray", bytearray(b"abc")),
            ("memoryview", memoryview(b"abc")),
            ("dict", {"a": run_a}),
            ("set", {run_a.run_id}),
            ("frozenset", frozenset({run_a.run_id})),
        ):
            with self.subTest(bad_runs=label):
                chronos, failures = chronology.resolve_campaign(bad_runs, planned)
                self.assertEqual(chronos, [])
                self.assertTrue(failures, f"{label} must fail closed")


if __name__ == "__main__":
    unittest.main()
