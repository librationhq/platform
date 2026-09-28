"""Pure models only: no child, namespace, Docker or runtime qualification."""
import contextlib
import io
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from tools import stranger_namespace as ns


def model():
    # Independently written finite history, not emitted by the supervisor.
    common = {"attempt": "fictional-attempt", "source_sha256": "a" * 64}
    leader = {"pid": 2, "start_ticks": 20}
    rows = [
        {"kind": "start", "scenario": "fast-orphan", "namespace": "pid:[1234]",
         "supervisor": {"pid": 1, "start_ticks": 10}},
        {"kind": "leader", "identity": leader},
        {"kind": "launching_closed"},
        {"kind": "reaped", "identity": leader, "exit_code": 0},
        {"kind": "reaped", "identity": {"pid": 3, "start_ticks": 30}, "exit_code": 0},
        {"kind": "empty", "basis": "waitid-ECHILD", "launching_closed": True},
        {"kind": "complete"},
    ]
    events = [{**common, "seq": i, **row} for i, row in enumerate(rows)]
    binding = {**common, "scenario": "fast-orphan", "namespace": "pid:[1234]",
               "supervisor": {"pid": 1, "start_ticks": 10},
               "container_id": "b" * 64, "created": "2026-09-28T00:00:00Z",
               "image_id": "sha256:" + "c" * 64, "container_state": "exited",
               "container_exit_code": 0, "oom_killed": False}
    return events, binding


def payload(events):
    return b"".join((json.dumps(row, sort_keys=True) + "\n").encode() for row in events)


def receipt(raw):
    # Rehash every mutated history: these negatives challenge semantics.
    return {"schema": 1, "attempt": "fictional-attempt", "source_sha256": "a" * 64,
            "events_bytes": len(raw), "events_sha256": hashlib.sha256(raw).hexdigest(),
            "record_count": len(raw.splitlines()), "outcome": "complete"}


class NamespaceRecordTest(unittest.TestCase):
    def test_independent_positive_is_consistency_not_runtime_qualification(self):
        events, binding = model()
        raw = payload(events)
        self.assertEqual(ns.validate_records(raw, receipt(raw), binding),
                         {"bounded_record_consistent": True, "runtime_qualified": False,
                          "ceremony_complete": False})

    def test_rehashed_lifecycle_corruptions_are_refused(self):
        original, binding = model()
        mutations = {
            "missing-start": original[1:],
            "missing-leader": [original[0], *original[2:]],
            "missing-launch-close": original[:2] + original[3:],
            "missing-leader-reap": original[:3] + original[4:],
            "empty-before-reaps": original[:3] + [original[5]] + original[3:5] + [original[6]],
            "complete-before-empty": original[:5] + [original[6], original[5]],
            "missing-complete": original[:-1],
            "duplicate-reap": original[:5] + [original[4]] + original[5:],
            "event-after-complete": original + [original[4]],
            "foreign-kind": original[:3] + [{**original[3], "kind": "unknown"}] + original[4:],
            "failure": original[:5] + [{**original[5], "kind": "failure", "reason": "timeout"}],
        }
        for name, rows in mutations.items():
            with self.subTest(name=name):
                rows = [{**row, "seq": i} for i, row in enumerate(rows)]
                raw = payload(rows)
                with self.assertRaises(ValueError):
                    ns.validate_records(raw, receipt(raw), binding)

    def test_rehashed_identity_status_and_terminal_corruptions_are_refused(self):
        changes = [(0, "supervisor", {"pid": 9, "start_ticks": 10}),
                   (0, "namespace", "pid:[9876]"), (0, "scenario", "unknown"),
                   (1, "identity", {"pid": 1, "start_ticks": 10}),
                   (3, "identity", {"pid": 2, "start_ticks": 999}),
                   (3, "exit_code", 1), (4, "exit_code", -9),
                   (4, "identity", {"pid": 3, "start_ticks": 0}),
                   (5, "basis", "empty-ps"), (5, "launching_closed", False),
                   (2, "attempt", "foreign"), (4, "source_sha256", "d" * 64),
                   (3, "seq", 100), (6, "synthetic", True),
                   (3, "exit_code", False)]
        for index, field, value in changes:
            with self.subTest(index=index, field=field):
                events, binding = model(); events[index][field] = value
                raw = payload(events)
                with self.assertRaises(ValueError):
                    ns.validate_records(raw, receipt(raw), binding)

    def test_receipt_and_outer_binding_corruptions_are_refused(self):
        events, binding = model(); raw = payload(events)
        bad_receipts = [{**receipt(raw), field: value} for field, value in
                        [("outcome", "failed"), ("record_count", 100), ("events_bytes", 0),
                         ("events_sha256", "d" * 64), ("attempt", "foreign"),
                         ("source_sha256", "d" * 64), ("schema", True), ("extra", 1)]]
        for bad in bad_receipts:
            with self.subTest(receipt=bad):
                with self.assertRaises(ValueError): ns.validate_records(raw, bad, binding)
        for field, value in [("container_id", "short"), ("created", "naive"),
                             ("image_id", "python:3.12-slim"), ("namespace", "pid:[0]"),
                             ("source_sha256", "short"), ("extra", 1),
                             ("container_exit_code", 137), ("container_exit_code", False),
                             ("container_state", "running"), ("oom_killed", True)]:
            with self.subTest(binding_field=field):
                with self.assertRaises(ValueError):
                    ns.validate_records(raw, receipt(raw), {**binding, field: value})

    def test_public_file_boundary_refuses_missing_truncated_and_duplicate_json(self):
        events, binding = model(); raw = payload(events)
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "events.jsonl").write_bytes(raw)
            (root / "receipt.json").write_text(json.dumps(receipt(raw)))
            self.assertTrue(ns.validate_directory(root, binding)["bounded_record_consistent"])
            (root / "receipt.json").unlink()
            with self.assertRaises((ValueError, OSError)): ns.validate_directory(root, binding)
            (root / "receipt.json").write_text('{"schema":1,')
            with self.assertRaises(ValueError): ns.validate_directory(root, binding)
        for corrupt in [raw[:-1], raw + b"\n", raw.replace(b'"seq": 0', b'"seq": 8, "seq": 0', 1)]:
            with self.subTest(raw=corrupt[:30]):
                with self.assertRaises(ValueError):
                    ns.validate_records(corrupt, receipt(corrupt), binding)

    def test_cli_keeps_model_unqualified_and_refuses_wrong_source_or_host(self):
        events, binding = model()
        actual = ns.source_digest()
        binding["source_sha256"] = actual
        for row in events: row["source_sha256"] = actual
        raw = payload(events); final = receipt(raw); final["source_sha256"] = actual
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "events.jsonl").write_bytes(raw)
            (root / "receipt.json").write_text(json.dumps(final))
            bind = root / "binding.json"; bind.write_text(json.dumps(binding))
            stdout, stderr = io.StringIO(), io.StringIO()
            args = ["validate-records", "--output", str(root), "--binding", str(bind)]
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                self.assertEqual(ns.main(args), 0)
                binding["source_sha256"] = "d" * 64; bind.write_text(json.dumps(binding))
                self.assertEqual(ns.main(args), 2)
                self.assertEqual(ns.main(["supervise", "--attempt", "fictional-attempt",
                                          "--scenario", "direct", "--output", str(root / "never")]), 2)
            self.assertFalse((root / "never").exists())
            result = json.loads(stdout.getvalue())
            self.assertFalse(result["runtime_qualified"])
            self.assertFalse(result["ceremony_complete"])

    def test_actual_supervisor_refuses_this_host_before_any_output(self):
        # Only the early host guard runs; no Popen/child/probe is permitted.
        with self.assertRaises(ValueError): ns.require_namespace_init()


if __name__ == "__main__":
    unittest.main()
