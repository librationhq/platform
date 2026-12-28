"""A model call that was refused or never connected is not billed. It must not use up the month's limit (0080), because behind the limit
no report is understood, and in an outage the protected lane of 5.1a(iv) no longer lifts a report whose language was read with low confidence.
Green on main 300a7e66, red with #3932 (d054d606). The state is held by rows and a closed port, by no clock."""
from __future__ import annotations

import os
import pathlib
import socket
import sys
import unittest
from functools import partial
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from evals.tranche.run_tranche import route_in_force  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_pipeline import _claim  # noqa: E402
from packages.spine.triage.order import triage_order  # noqa: E402
from packages.spine.understand import pipeline, prompts, router, spend  # noqa: E402
from packages.spine.understand.client import CallResult  # noqa: E402

T, RELEASE = db_util.TENANT, "issue-taxonomy/v0"


class RefusedCallsAndTheMonthLimit(unittest.TestCase):
    def setUp(self):
        db_util.start_db()
        self.addCleanup(db_util.stop_db)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        self.route = route_in_force(self.conn, None)
        self.enterContext(patch.dict(os.environ, {router.PROVIDERS[self.route.provider].key_env: "fictional"}))
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            closed = s.getsockname()[1]
        self.refused = router.build_call(provider=self.route.provider, model=self.route.model_id, first_progress_seconds=6.0,
                                         hard_timeout_seconds=30.0, max_tokens=2048, host="127.0.0.1", port=closed, tls=False)
        before, = self.conn.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (T,)).fetchone()
        self.conn.execute(
            "INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, model_version, prompt_hash, input_refs, output, tokens_in, "
            "tokens_out, source_refs) VALUES (%s, %s, 'u1', 'm', 'v', %s, '[]', '{}', 0, %s, '[\"report:1\"]')",
            (T, before, b"\x00", int(199.998 / 15 * 1e6)))
        self.assertFalse(spend.spend_ceiling_reached(self.conn, tenant_id=T))

    def understand(self, text, call, tier="normal"):
        card = str(self.conn.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (T,)).fetchone()[0])
        self.conn.execute("INSERT INTO spine.reports (tenant_id, card_id, source_channel, verification_tier, content_text, provenance, "
                          "intake_priority) VALUES (%s, %s, 'member_web', 'unverified', %s, '{}', %s)", (T, card, text, tier))
        graph = prompts.graph_release_in_force(self.conn)
        out = pipeline.run_pipeline(
            self.conn, tenant_id=T, card_id=card, call=call, input_refs=[f"report:{card}"], taxonomy_release=RELEASE,
            prompts=partial(prompts.prompts_for, self.conn, card, taxonomy_release=RELEASE, graph_release=graph), graph_release=graph,
            model_for=lambda step: (self.route.model_id, self.route.model_version), provider=self.route.provider)
        return card, out

    def test_a_call_that_never_connected_does_not_stop_the_next_report(self):
        self.understand("The fictional hall light flickers.", self.refused)
        asked = []

        def answering(step, prompt, on_progress):
            asked.append(step)
            on_progress()
            return CallResult(_claim(step, **({"emergency_like": True} if step == "u1" else {})), 1200, 30, self.route.model_id)

        _, out = self.understand("My friend in the fictional reading room will not wake up and I cannot find anybody.", answering)
        self.assertNotIn("spend_ceiling", out["causes"], "nothing was billed, and the next report was not read by the model")
        self.assertIn("u1", asked)

    def test_an_outage_keeps_the_protected_lane(self):
        ordinary, _ = self.understand("The fictional hall light flickers.", self.refused)
        protected, _ = self.understand("Fictional: ayuda por favor, puerta, amigo, no sale.", self.refused, "lep_low_confidence")
        self.assertEqual([c["card_id"] for c in triage_order(self.conn, tenant_id=T)], [protected, ordinary],
                         "the report whose language was read with low confidence waits behind an older ordinary one")


if __name__ == "__main__":
    unittest.main()
