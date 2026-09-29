"""Maker 4677 scratch observer, never a test: runs journey 1 UNCHANGED with
worker.beat wrapped so each beat prints the emergency_handoff organ's value
and the handoff_progress operations staged so far (a read-only SELECT on the
beat's own autocommit connection, taken after the beat returned)."""
import sys
import unittest

from packages.spine import worker

real = worker.beat


def observed(conn, *args, **kwargs):
    out = real(conn, *args, **kwargs)
    ops = conn.execute(
        "SELECT payload->>'operation', payload->>'from_phase', payload->>'to_phase',"
        " payload->>'reason_code' FROM spine.event_staging"
        " WHERE literal='redirect.handoff_progress' ORDER BY staging_seq").fetchall()
    pages = conn.execute("SELECT page_status FROM spine.emergency_handoffs").fetchall()
    print("J1_BEAT", {k: v for k, v in (out.get("emergency_handoff") or {}).items() if v},
          "| progress:", ops, "| page_status:", pages, file=sys.stderr, flush=True)
    return out


worker.beat = observed
unittest.main(module="packages.spine.tests.test_journey_1_member_reports", argv=["j1", "-v"])
