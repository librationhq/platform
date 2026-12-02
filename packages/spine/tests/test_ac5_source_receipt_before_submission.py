"""An AC-5 queue read can include backlog, but cannot precede the receipt it measures."""
from __future__ import annotations

from dataclasses import replace
import unittest

from tools import ac5_chronology, ac5_qualification


def _build_four_receipt_run(*, equal_timestamps: bool = False):
    plan = ac5_qualification.fixtures()[:4]
    planned = {fixture.key: fixture for fixture in plan}
    observations = []
    cursor = 10_000
    for idx, fixture in enumerate(plan):
        receipt = f"fictional-chronology-receipt-{idx}"
        ev = ("outage", f"fictional-chronology-ev-{idx}")
        if equal_timestamps:
            arrival = poll_at = visible = after_at = finished = cursor
        else:
            arrival = cursor
            poll_at = cursor + 10
            visible = cursor + 20
            after_at = cursor + 30
            finished = cursor + 40
            cursor = finished + 10
        poll = ac5_chronology.PollPage(
            at_ns=poll_at,
            page=(),
            evidence=(("pending", None), ("pending", None)),
            prior_sources={},
        )
        observations.append(ac5_chronology.ChronologyObservation(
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
    return ac5_chronology.ChronologyRun("fictional-chronology-receipt", tuple(observations)), planned


class ReceiptBeforeSubmission(unittest.TestCase):
    def test_an_existing_backlog_identity_cannot_be_assigned_to_a_later_submission(self):
        run, planned = _build_four_receipt_run()
        first, second, earlier, later = run.observations
        self.assertLess(earlier.finished_ns, later.arrival_ns)
        self.assertIsNotNone(earlier.after_pass)

        for phase in ("poll", "landing", "after"):
            for future in (False, True):
                with self.subTest(phase=phase, future=future):
                    identity = later.intake_id if future else "fictional-independent-backlog"
                    if phase == "poll":
                        poll = ac5_chronology.PollPage(earlier.arrival_ns, ((identity, 3),), None, {}, None)
                        changed = replace(earlier, polling_pages=(poll, *earlier.polling_pages))
                    elif phase == "landing":
                        changed = replace(earlier, observed_queue=(*earlier.observed_queue, identity))
                    else:
                        changed = replace(earlier, after_pass=(*earlier.after_pass, (identity, 3)))
                    observed = replace(run, observations=(first, second, changed, later))
                    actual = ac5_chronology.resolve(observed, planned)
                    self.assertEqual(bool(actual.failures), future, actual.failures)

    def test_future_receipt_in_prior_sources_case_variants_and_timestamp_ties_are_refused(self):
        run, planned = _build_four_receipt_run(equal_timestamps=True)
        first, second, earlier, later = run.observations
        # Baseline equal-timestamp tie run stays valid (preserves before/GET/after order).
        self.assertEqual(ac5_chronology.resolve(run, planned).failures, [])

        # Future receipt hidden via case variant in queue page or inside prior_sources/after_prior_sources.
        variants = {
            "case_variant_poll": replace(
                earlier,
                polling_pages=(
                    ac5_chronology.PollPage(earlier.arrival_ns, ((later.intake_id.upper(), 3),), None, {}),
                    *earlier.polling_pages,
                ),
            ),
            "case_variant_landing": replace(
                earlier,
                observed_queue=(*earlier.observed_queue, later.intake_id.upper()),
            ),
            "future_in_landing_prior_sources": replace(
                earlier,
                prior_sources={later.intake_id: ("outage", "fictional-premature-ev")},
            ),
            "future_in_after_prior_sources": replace(
                earlier,
                after_prior_sources={later.intake_id.upper(): ("outage", "fictional-premature-after-ev")},
            ),
        }
        for label, changed in variants.items():
            with self.subTest(variant=label):
                observed = replace(run, observations=(first, second, changed, later))
                actual = ac5_chronology.resolve(observed, planned)
                self.assertTrue(
                    any("before its intake" in f for f in actual.failures),
                    f"{label}: expected before-intake failure, got {actual.failures}",
                )

        # Case-mismatched earlier receipt on page or in prior_sources also fails closed.
        mismatch_obs = replace(
            earlier,
            observed_queue=(first.intake_id.upper(), earlier.intake_id),
        )
        mismatch_res = ac5_chronology.resolve(replace(run, observations=(first, second, mismatch_obs, later)), planned)
        self.assertTrue(any("case-mismatched campaign receipt" in f for f in mismatch_res.failures), mismatch_res.failures)


if __name__ == "__main__":
    unittest.main()
