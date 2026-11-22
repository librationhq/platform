"""Drive the observer's ordinary loop with fictional in-process seams."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from packages.spine import page_delivery, paging
from packages.spine.api.app import app
from packages.spine.operations import beat_watch as observer
from packages.spine.operations.alert_port import FictionalLocalPort, Outcome

DSN = "hostaddr=127.0.0.1 dbname=fictional"
FICTIONAL_TENANT = "00000000-0000-4000-8000-000000000001"


def reading(mark, now, monotonic):
    return dict(outcome="read", observed_tenant_id=FICTIONAL_TENANT, mark=f"2026-01-01T00:00:{mark:02}+00:00",
                db_time=f"2026-01-01T00:00:{now:02}+00:00",
                mono_start=monotonic, mono_end=monotonic)


class StoppedBeatRunner(unittest.TestCase):
    def config(self, folder):
        return observer.Config(
            observer_id="fictional-observer", tenant_id=FICTIONAL_TENANT,
            configured_generation="fictional-generation", enabled=True,
            expected_since="2026-01-01T00:00:00+00:00", mode="fictional_local",
            state_dir=folder, receiver_id="fictional-receiver",
            socket_path=str(Path(folder) / "receiver.sock"),
            policy=observer.Policy(
                policy_id="fictional-policy", poll_seconds=0.15, stale_seconds=2.5,
                corroboration_seconds=0.4, startup_grace_seconds=3, clock_tolerance_seconds=0.3,
                connect_timeout_seconds=1, statement_timeout_seconds=1, io_timeout_seconds=0.4,
                retry_seconds=0.2, max_attempts=4, alert_unavailable=True,
            ),
        )

    def test_console_alarm_read_requires_a_signed_in_operator(self):
        response = TestClient(app).get("/api/console/beat-alarm")
        self.assertEqual(response.status_code, 401)

    def test_independent_loop_pages_a_stopped_worker_and_runs_the_normal_delivery(self):
        with tempfile.TemporaryDirectory(prefix="alarm-", dir="/tmp") as folder:
            config = self.config(folder)
            observer.initialize(config)
            connection = MagicMock()
            connection.__enter__.return_value = connection
            connection.cursor.return_value.__enter__.return_value = connection.cursor.return_value
            connection.cursor.return_value.fetchone.return_value = (config.tenant_id,)
            samples = [reading(3, 3, 0), reading(3, 7, 4), reading(3, 8, 5)]
            with (patch.object(observer, "probe", side_effect=samples),
                  patch.object(observer.time, "sleep"),
                  patch.object(FictionalLocalPort, "submit", return_value=Outcome("refused", "temporary_refusal")),
                  patch.object(observer, "write_connection", create=True, return_value=connection),
                  patch.object(paging, "page_stopped_beat", create=True,
                               side_effect=[{"stopped_beat_pages": 1}, {"stopped_beat_pages": 0}]) as page,
                  patch.object(page_delivery, "beat", return_value={"frozen": "campus", "held": 1}) as deliver):
                observer.run(config, samples=len(samples), dsn=DSN)
            self.assertEqual(page.call_count, 2)
            self.assertEqual(
                {entry.kwargs["episode_id"] for entry in page.call_args_list},
                {page.call_args.kwargs["episode_id"]},
            )
            self.assertEqual(page.call_args.kwargs["tenant_id"], config.tenant_id)
            self.assertEqual(deliver.call_count, 2)
            self.assertIs(deliver.call_args_list[0].kwargs["wire"], deliver.call_args.kwargs["wire"])
            journal = observer.Journal(config, readonly=True)
            try:
                self.assertEqual([a["page"] for a in journal.export()["alarms"]], ["written", "exists"])
                self.assertTrue(all(a["delivery"]["frozen"] == "campus" for a in journal.export()["alarms"]))
            finally:
                journal.close()

    def test_observation_only_writes_no_mark_or_page(self):
        with tempfile.TemporaryDirectory(prefix="alarm-", dir="/tmp") as folder:
            config = replace(self.config(folder), mode="observation_only", receiver_id=None, socket_path=None)
            observer.initialize(config)
            with (patch.object(observer, "probe", return_value=reading(3, 7, 4)),
                  patch.object(FictionalLocalPort, "submit") as receive,
                  patch.object(observer, "write_connection", create=True) as write,
                  patch.object(page_delivery, "beat") as deliver):
                observer.run(config, samples=1, dsn=DSN)
            write.assert_not_called()
            deliver.assert_not_called()
            receive.assert_not_called()
