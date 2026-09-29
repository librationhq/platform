"""Door 4678's journey-1 observer (report-only apparatus, never a test): runs journey 1
UNCHANGED; after each beat returns, prints the emergency_handoff organ's non-empty
values, the staged handoff_progress operations, the episode rows, and how many
handoff_progress facts the chain SEALED (spine.events) or QUARANTINED."""
import sys
import unittest

from packages.spine import worker

real = worker.beat
n = [0]


def watched(conn, *args, **kwargs):
    out = real(conn, *args, **kwargs)
    n[0] += 1
    ops = conn.execute("SELECT payload->>'operation',payload->>'from_phase',payload->>'to_phase',"
                       "payload->>'reason_code' FROM spine.event_staging "
                       "WHERE literal='redirect.handoff_progress' ORDER BY staging_seq").fetchall()
    eps = conn.execute("SELECT phase,manual_reason,page_status,origin_basis FROM spine.emergency_handoffs").fetchall()
    sealed = conn.execute("SELECT count(*) FROM spine.events WHERE literal='redirect.handoff_progress'").fetchone()[0]
    quarantined = conn.execute("SELECT count(*) FROM spine.staging_quarantine "
                               "WHERE staging_row->>'literal'='redirect.handoff_progress'").fetchone()[0]
    organ = out.get("emergency_handoff")
    print("J1W_BEAT", n[0], {k: v for k, v in (organ or {}).items() if v} if isinstance(organ, dict) else organ,
          "| err:", out.get("errors", {}).get("emergency_handoff"), "| progress:", ops, "| episodes:", eps,
          "| sealed:", sealed, "| quarantined:", quarantined, file=sys.stderr, flush=True)
    return out


worker.beat = watched
unittest.main(module="packages.spine.tests.test_journey_1_member_reports", argv=["j1w", "-v"])
