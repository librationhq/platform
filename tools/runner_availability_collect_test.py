"""Ordinary off-runner collection from a fictional authenticated transport through the public CLIs."""

from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner_availability_test as fixture

ENTRY = Path(__file__).with_name("runner_availability_collect.py")
REPO = "librationhq/platform"
GROUP = "orgs/librationhq/actions/runner-groups/11/runners"
RUN = "repos/librationhq/platform/actions/runs/683"
JOBS = RUN + "/attempts/1/jobs"
PAGE = "?per_page=100&page=1"


class Collection(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)
        self.app = self.folder / "fictional-app"
        self.app.write_text(
            f"#!{sys.executable}\n"
            + """from pathlib import Path
import json, subprocess, sys
root = Path(__file__).parent
assert sys.argv[1:7] == ["api","--method","GET","--include","--header","Cache-Control: no-cache"]
assert len(sys.argv) == 10 and sys.argv[8] == "--jq"
path = sys.argv[7]
with (root/"seen").open("a") as stream: print(path,file=stream)
record=json.loads((root/"responses").read_text())[path]
if record.get("denied"):
    print("fictional transport detail",file=sys.stderr)
    sys.exit(1)
print("HTTP/2.0 " + record.get("status","200 OK"))
print("Date: " + record["date"])
if record.get("duplicate_date"): print("Date: " + record["date"])
if record.get("next"): print('Link: <https://example.edu/next>; rel="next"')
if record.get("raw_link"): print("Link: " + record["raw_link"])
print(flush=True)
if "raw_body" in record:
    sys.stdout.write(record["raw_body"])
else:
    subprocess.run(["jq","-c",sys.argv[9]],input=json.dumps(record["body"]).encode(),check=True)
""",
            encoding="utf-8",
        )
        self.app.chmod(0o700)
        policy = json.loads(json.dumps(fixture.POLICY).replace(fixture.REPO["full_name"], REPO))
        (self.folder / "policy.json").write_text(json.dumps(policy))

    def records(self, waited=600):
        now = datetime.now(timezone.utc).replace(microsecond=0)
        sample = fixture.fixture(waited)

        def convert(value):
            if isinstance(value, dict):
                return {k: convert(v) for k, v in value.items()}
            if isinstance(value, list):
                return [convert(v) for v in value]
            if isinstance(value, str):
                if value.startswith("2026-11-24T"):
                    value = now + (datetime.fromisoformat(value) - fixture.BASE) - timedelta(seconds=waited)
                    return value.strftime("%Y-%m-%dT%H:%M:%SZ")
                return value.replace(fixture.REPO["full_name"], REPO)
            return value

        sample = convert(sample)
        sample["latest"]["body"]["ordinary_unused"] = "discard this fictional field"
        sample["latest"]["body"]["repository"]["ordinary_unused"] = "discard"
        sample["jobs"]["body"]["jobs"][0]["steps"] = [{"name": "discard"}]
        sample["inventory"]["body"]["runners"][0]["labels"][0]["id"] = 100
        return {
            path: {"date": format_datetime(now, usegmt=True), "body": sample[k]["body"]}
            for path, k in ((GROUP + PAGE, "inventory"), (JOBS + PAGE, "jobs"), (RUN, "latest"))
        }

    def collect(self, responses, inventory=True):
        (self.folder / "responses").write_text(json.dumps(responses))
        (self.folder / "seen").write_text("")
        args = [
            sys.executable,
            "-I",
            str(ENTRY),
            "--policy",
            str(self.folder / "policy.json"),
            "--gh-app",
            str(self.app),
            "--run-id",
            "683",
            "--attempt",
            "1",
        ]
        if inventory:
            args.extend(["--inventory-app", str(self.app)])
        return subprocess.run(
            args,
            cwd=self.folder,
            env={"PATH": os.defpath, "HOME": str(self.folder)},
            capture_output=True,
            text=True,
            timeout=15,
        )

    def diagnosis(self, got, code, text=""):
        self.assertEqual(got.returncode, 0, got.stderr)
        receipt = json.loads(got.stdout)
        path = self.folder / "sample.json"
        path.write_text(got.stdout)
        args = [
            sys.executable,
            "-I",
            str(fixture.ENTRY),
            "--policy",
            str(self.folder / "policy.json"),
            "--run-id",
            "683",
            "--attempt",
            "1",
            "--evaluated-at",
            receipt["evaluated_at"],
            str(path),
        ]
        verdict = subprocess.run(args, capture_output=True, text=True, timeout=5)
        self.assertEqual(verdict.returncode, code, verdict.stderr)
        self.assertEqual(verdict.stderr, "")
        self.assertIn(text, verdict.stdout)
        if not text:
            self.assertEqual(verdict.stdout, "")
        return receipt

    def test_stalled_at_threshold_uses_only_named_gets_and_fields(self):
        records = self.records()
        receipt = self.diagnosis(self.collect(records), 1, "scoped runner offline")
        self.assertEqual((self.folder / "seen").read_text().splitlines(), [GROUP + PAGE, JOBS + PAGE, RUN])
        self.assertEqual(receipt["inventory"]["endpoint"], "/" + GROUP)
        self.assertNotIn("ordinary_unused", str(receipt))
        self.assertNotIn("steps", receipt["jobs"]["body"]["jobs"][0])
        self.assertEqual(
            receipt["inventory"]["body"]["runners"][0]["labels"][0],
            {"type": "custom", "name": "fictional-guest"},
        )
        self.diagnosis(self.collect(self.records(599)), 0)

    def test_latest_cancellation_supersession_and_job_progress_are_silent(self):
        for action in ("cancel", "retry", "progress"):
            with self.subTest(action=action):
                records = self.records()
                if action == "cancel":
                    records[RUN]["body"].update(status="completed", conclusion="cancelled")
                elif action == "retry":
                    records[RUN]["body"]["run_attempt"] = 2
                else:
                    job = records[JOBS + PAGE]["body"]["jobs"][1]
                    job.update(
                        status="in_progress",
                        runner_id=43,
                        runner_name="fictional-mac",
                        runner_group_id=11,
                        runner_group_name="fictional-group",
                    )
                self.diagnosis(self.collect(records), 0)

    def test_no_inventory_authority_or_ambiguous_inventory_preserves_queue_observation(self):
        for action in ("omit", "denied", "stale", "wrong-runner", "incomplete"):
            with self.subTest(action=action):
                records = self.records()
                inventory = records[GROUP + PAGE]
                if action == "denied":
                    inventory["denied"] = True
                elif action == "stale":
                    inventory["date"] = format_datetime(
                        datetime.now(timezone.utc) - timedelta(minutes=3), usegmt=True
                    )
                elif action == "wrong-runner":
                    inventory["body"]["runners"][0]["id"] = 12
                elif action == "incomplete":
                    inventory["next"] = True
                got = self.collect(records, inventory=action != "omit")
                receipt = self.diagnosis(got, 1, "runner state was unknown")
                self.assertIsNone(receipt["inventory"])
                self.assertNotIn("transport detail", got.stderr)
                if action == "omit":
                    self.assertEqual((self.folder / "seen").read_text().splitlines(), [JOBS + PAGE, RUN])

    def test_queue_requires_fresh_ordered_complete_200_records(self):
        for action in (
            "stale",
            "future",
            "older-latest",
            "status",
            "no-field",
            "duplicate-date",
            "next",
            "missing-latest",
            "wrong-completed-attempt",
        ):
            with self.subTest(action=action):
                records = self.records()
                now = datetime.now(timezone.utc).replace(microsecond=0)
                if action == "stale":
                    records[JOBS + PAGE]["date"] = format_datetime(now - timedelta(seconds=65), usegmt=True)
                elif action == "future":
                    records[RUN]["date"] = format_datetime(now + timedelta(minutes=2), usegmt=True)
                elif action == "older-latest":
                    records[RUN]["date"] = format_datetime(now - timedelta(seconds=2), usegmt=True)
                elif action == "status":
                    records[JOBS + PAGE]["status"] = "304 Not Modified"
                elif action == "no-field":
                    del records[JOBS + PAGE]["body"]["jobs"][1]["runner_id"]
                elif action == "duplicate-date":
                    records[RUN]["duplicate_date"] = True
                elif action == "missing-latest":
                    del records[RUN]["body"]["created_at"]
                    records[RUN]["body"].update(status="completed", conclusion="cancelled")
                elif action == "wrong-completed-attempt":
                    records[JOBS + PAGE]["body"]["jobs"][0]["run_attempt"] = 2
                    records[RUN]["body"].update(status="completed", conclusion="cancelled")
                else:
                    records[JOBS + PAGE]["next"] = True
                got = self.collect(records)
                self.assertNotEqual(got.returncode, 0)
                self.assertEqual(got.stdout, "")
                self.assertIn("could not be collected", got.stderr)

    def test_unquoted_next_link_duplicate_json_key_and_non_object_body_refused(self):
        deep_json = '{"a":' * 2000 + '1' + '}' * 2000
        for case, mutate in (
            ("unquoted-rel-next", lambda r: r[JOBS + PAGE].update(raw_link="<https://example.edu/p2>; rel=NEXT")),
            ("multi-rel-prev-next", lambda r: r[JOBS + PAGE].update(raw_link='<https://example.edu/p2>; rel="prev next"')),
            ("multi-rel-last-next", lambda r: r[JOBS + PAGE].update(raw_link='<https://example.edu/p2>; rel="last next"')),
            ("duplicate-json-key", lambda r: r[RUN].update(raw_body='{"id":683,"id":683}')),
            ("non-object-json", lambda r: r[RUN].update(raw_body="[]")),
            ("nan-json-constant", lambda r: r[RUN].update(raw_body='{"id":NaN}')),
            ("inf-json-constant", lambda r: r[RUN].update(raw_body='{"id":Infinity}')),
            ("deeply-nested-json", lambda r: r[RUN].update(raw_body=deep_json)),
        ):
            with self.subTest(case=case):
                records = self.records()
                mutate(records)
                got = self.collect(records)
                self.assertEqual(got.returncode, 2)
                self.assertEqual(got.stdout, "")
                self.assertIn("could not be collected", got.stderr)

        # Verify _has_next_link is strictly linear (no ReDoS) and matches RFC 8288 relation tokens.
        import time
        from runner_slot_records import collect as slot_collect
        t0 = time.monotonic()
        self.assertFalse(slot_collect._has_next_link(['rel="' + ("next " * 20000) + "x"]))
        self.assertLess(time.monotonic() - t0, 0.5)
        for header, expected in (
            ('<https://example.edu/p2>; rel="next"', True),
            ('<https://example.edu/p2>; rel="prev next"', True),
            ('<https://example.edu/p2>; rel="last next"', True),
            ('<https://example.edu/p2>; rel=NEXT', True),
            ('<https://example.edu/p2>; rel="nextpage"', False),
        ):
            with self.subTest(header=header):
                self.assertEqual(slot_collect._has_next_link([header]), expected)

        # Verify slot_records/collect.py CLI catches RecursionError and NaN cleanly (exit 1, no traceback).
        slot_entry = Path(__file__).resolve().parent / "runner_slot_records" / "collect.py"
        workflow_list = f"repos/{REPO}/actions/workflows/115/runs{PAGE}"
        for case, raw_body in (("nan", '{"total_count":NaN}'), ("deep", deep_json)):
            with self.subTest(slot_cli_case=case):
                records = {
                    workflow_list: {
                        "date": format_datetime(datetime.now(timezone.utc), usegmt=True),
                        "raw_body": raw_body,
                    }
                }
                (self.folder / "responses").write_text(json.dumps(records))
                got = subprocess.run(
                    [sys.executable, "-I", str(slot_entry), "--gh-app", str(self.app), "--workflow-id", "115"],
                    cwd=self.folder,
                    env={"PATH": os.defpath, "HOME": str(self.folder)},
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(got.returncode, 1)
                self.assertEqual(got.stdout, "")
                self.assertIn("could not be collected completely", got.stderr)
                self.assertNotIn("Traceback", got.stderr)

    def test_malformed_headers_bounded_stream_and_non_finite_floats_refused(self):
        import time
        from unittest.mock import patch
        from runner_slot_records import collect as slot_collect

        now_date = format_datetime(datetime.now(timezone.utc), usegmt=True)
        raw_emitter = self.folder / "raw-emitter"
        raw_emitter.write_text(
            f"#!{sys.executable}\n"
            "import pathlib, sys\n"
            "sys.stdout.buffer.write(pathlib.Path(sys.argv[1]).read_bytes())\n",
            encoding="utf-8",
        )
        raw_emitter.chmod(0o700)

        def call_raw(payload_bytes):
            payload = self.folder / "raw.http"
            payload.write_bytes(payload_bytes)
            return slot_collect.response([str(raw_emitter), str(payload)])

        # Valid CRLF, HTTP/2 without reason phrase, and trailing-space status line succeed.
        for status_line, sep in (
            ("HTTP/2.0 200 OK", "\r\n"),
            ("HTTP/2 200", "\r\n"),
            ("HTTP/2.0 200 ", "\n"),
        ):
            with self.subTest(valid_status=status_line, sep=repr(sep)):
                body = f'{status_line}{sep}Date: {now_date}{sep}{sep}{{"ok": 1.5}}'.encode("ascii")
                _at, parsed = call_raw(body)
                self.assertEqual(parsed, {"ok": 1.5})

        # Defect 1: malformed header lines must not silently truncate Link or second Date headers.
        malformed_cases = (
            ("missing-colon-before-next", f"HTTP/2.0 200 OK\r\nDate: {now_date}\r\nNoColonHere\r\nLink: <https://example.edu/p2>; rel=\"next\"\r\n\r\n{{}}"),
            ("missing-colon-before-second-date", f"HTTP/2.0 200 OK\nDate: {now_date}\nBrokenLine\nDate: {now_date}\n\n{{}}"),
            ("obs-fold-space-first-line", f"HTTP/2.0 200 OK\n leading-space\nDate: {now_date}\nLink: <https://example.edu/p2>; rel=\"next\"\n\n{{}}"),
            ("obs-fold-space-before-next", f"HTTP/2.0 200 OK\nDate: {now_date}\n continued\nLink: <https://example.edu/p2>; rel=\"next\"\n\n{{}}"),
            ("obs-fold-space-after-other-header", f"HTTP/2.0 200 OK\nDate: {now_date}\nX-Other: a\n continued\n\n{{}}"),
            ("obs-fold-tab-after-other-header", f"HTTP/2.0 200 OK\nDate: {now_date}\nX-Other: a\n\tcontinued\n\n{{}}"),
            ("obs-fold-tab-before-next", f"HTTP/2.0 200 OK\nDate: {now_date}\n\tcontinued\nLink: <https://example.edu/p2>; rel=\"next\"\n\n{{}}"),
            ("mbox-from-before-next", f"HTTP/2.0 200 OK\nDate: {now_date}\nFrom user@example.edu Thu Jan  1 00:00:00 2026\nLink: <https://example.edu/p2>; rel=\"next\"\n\n{{}}"),
            ("mbox-from-alone", f"HTTP/2.0 200 OK\nDate: {now_date}\nFrom user@example.edu Thu Jan  1 00:00:00 2026\n\n{{}}"),
            ("space-before-colon", f"HTTP/2.0 200 OK\nDate: {now_date}\nX-Space : val\n\n{{}}"),
            ("bare-cr-in-header", f"HTTP/2.0 200 OK\nDate: {now_date}\nX-Cr: a\rb\n\n{{}}"),
            ("nul-in-header", f"HTTP/2.0 200 OK\nDate: {now_date}\nX-Nul: a\x00b\n\n{{}}"),
        )
        for case, raw_http in malformed_cases:
            with self.subTest(malformed_header=case):
                with self.assertRaises(ValueError):
                    call_raw(raw_http.encode("ascii"))

        # Defect 2b: non-finite JSON floats (1e400, -1e400, 1e309) must be rejected.
        for case, raw_body in (
            ("pos-1e400", '{"id": 1e400}'),
            ("neg-1e400", '{"id": -1e400}'),
            ("pos-1e309", '{"id": 1e309}'),
        ):
            with self.subTest(non_finite_float=case):
                with self.assertRaises(ValueError):
                    call_raw(f"HTTP/2.0 200 OK\r\nDate: {now_date}\r\n\r\n{raw_body}".encode("ascii"))

        # Also verify non-finite float via CLI fails closed (exit 2).
        records = self.records()
        records[RUN].update(raw_body='{"id": 1e400}')
        got = self.collect(records)
        self.assertEqual(got.returncode, 2)
        self.assertEqual(got.stdout, "")
        self.assertIn("could not be collected", got.stderr)

        # Defect 2a: subprocess stdout must be streamed bounded to MAX_RESPONSE_BYTES + 1
        # and terminate the child early rather than buffering until EOF.
        marker = self.folder / "unbounded_marker"
        streamer = self.folder / "oversized-streamer"
        streamer.write_text(
            f"#!{sys.executable}\n"
            "import pathlib, sys, time\n"
            f"sys.stdout.buffer.write(b'HTTP/2.0 200 OK\\r\\nDate: {now_date}\\r\\n\\r\\n' + b'x' * 4096)\n"
            "sys.stdout.buffer.flush()\n"
            "time.sleep(2.0)\n"
            f"pathlib.Path({str(marker)!r}).write_text('finished', encoding='utf-8')\n",
            encoding="utf-8",
        )
        streamer.chmod(0o700)
        t0 = time.monotonic()
        with patch.object(slot_collect, "MAX_RESPONSE_BYTES", 1024):
            with self.assertRaisesRegex(ValueError, "exceeds bound"):
                slot_collect.response([str(streamer)])
        elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 1.2, f"response() buffered until EOF ({elapsed:.2f}s) instead of stopping at bound")
        self.assertFalse(marker.exists(), "oversized child was not killed before finishing")

        # Exact bound succeeds; bound + 1 fails.
        exact_payload = f'HTTP/2.0 200 OK\r\nDate: {now_date}\r\n\r\n{{"a":1}}'.encode("ascii")
        with patch.object(slot_collect, "MAX_RESPONSE_BYTES", len(exact_payload)):
            _at, parsed = call_raw(exact_payload)
            self.assertEqual(parsed, {"a": 1})
        with patch.object(slot_collect, "MAX_RESPONSE_BYTES", len(exact_payload) - 1):
            with self.assertRaisesRegex(ValueError, "exceeds bound"):
                call_raw(exact_payload)

        # Mid-stream stall enforces COMMAND_TIMEOUT and kills/reaps the child.
        stall_marker = self.folder / "stall_marker"
        staller = self.folder / "staller"
        staller.write_text(
            f"#!{sys.executable}\n"
            "import pathlib, sys, time\n"
            "sys.stdout.buffer.write(b'HTTP/2.0 200 OK\\r\\n')\n"
            "sys.stdout.buffer.flush()\n"
            "time.sleep(3.0)\n"
            f"pathlib.Path({str(stall_marker)!r}).write_text('finished', encoding='utf-8')\n",
            encoding="utf-8",
        )
        staller.chmod(0o700)
        t0 = time.monotonic()
        with patch.object(slot_collect, "COMMAND_TIMEOUT", 0.4):
            with self.assertRaises(subprocess.TimeoutExpired):
                slot_collect.response([str(staller)])
        self.assertLess(time.monotonic() - t0, 1.5)
        self.assertFalse(stall_marker.exists())


if __name__ == "__main__":
    unittest.main()
