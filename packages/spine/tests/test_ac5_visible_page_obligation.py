"""Check the same public rank across evidence windows on polls and first actionable pages."""
import unittest
from dataclasses import replace

from packages.spine.tests.test_ac5_campaign_observations import collect
from tools import ac5_qualification as grader


class VisiblePageObligation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures = grader.fixtures()
        controls = fixtures[:3]  # independently display all three ranks
        cls.runs = {}
        for target in (f for f in fixtures if f.group == "model_refusal" and f.key.endswith(("001", "002", "003"))):
            cls.runs[target.priority] = collect("fictional-rank-window", roster=(*controls, target))
        cls.ordinary_outage = collect("fictional-attribution", roster=fixtures[:4])

    def grade(self, run, changed):
        rows = (*run.observations[:-1], changed)
        # Recompute comparisons from public pages, independent of the original quoted page.
        return grader.check_priority(replace(run, observations=rows, priority=()),
                                     {r.intake_id: r.priority for r in rows})

    def test_all_possible_provider_states_determine_the_owed_rank_on_either_page(self):
        # Pre-landing non-actionable polls owe rank_before_floor on pending;
        # Ruling 264 owes LEP rank 2 from its first actionable landing onward
        # (1 once a native refusal commits).
        phase_lanes = {
            "poll": {"ordinary": (3, 3, 1), "tripwire": (1, 1, 1), "lep": (3, 2, 1)},
            "actionable": {"ordinary": (3, 3, 1), "tripwire": (1, 1, 1), "lep": (2, 2, 1)},
        }
        for phase, lanes in phase_lanes.items():
            for lane, ranks in lanes.items():
                run = self.runs[lane]
                target = run.observations[-1]
                facts = (("pending", None), ("outage", "fictional-earlier-outage"), target.assigned_evidence)
                for left in (None, 0, 1, 2):
                    for right in (None, 0, 1, 2):
                        earliest = 0 if left is None else left
                        latest = 2 if right is None else right
                        if earliest > latest:
                            continue
                        possible = set(ranks[earliest:latest + 1])
                        evidence = (facts[left] if left is not None else None,
                                    facts[right] if right is not None else None)
                        for displayed in (1, 2, 3):
                            with self.subTest(lane=lane, left=left, right=right, phase=phase, displayed=displayed):
                                page = sorted(((key, displayed if key == target.intake_id else old)
                                               for key, old in zip(target.observed_queue, target.observed_ranks)),
                                              key=lambda pair: pair[1])
                                if phase == "poll":
                                    poll = grader.PollPage(target.arrival_ns, page, evidence, target.prior_sources,
                                                           (target.intake_id, target.intake_card_id, "received", False))
                                    changed = replace(target, polling_pages=(poll,))
                                else:
                                    ids, order = zip(*page)
                                    changed = replace(target, polling_pages=(), observed_queue=ids,
                                                      observed_ranks=order, landing_evidence=evidence)
                                failures = self.grade(run, changed)
                                if possible == {displayed}:
                                    self.assertEqual(failures, [])
                                elif displayed in possible:
                                    self.assertTrue(failures)
                                    self.assertTrue(all("unknown order" in f for f in failures), failures)
                                else:
                                    self.assertTrue(any("expected effective rank" in f for f in failures), failures)

    def test_a_constant_displayed_rank_does_not_date_an_assigned_commit_before_that_get(self):
        run = self.ordinary_outage
        target = run.observations[-1]
        assigned = target.assigned_evidence
        terminal = (target.intake_id, target.intake_card_id, "closed_not_campus", "fictional-terminal-version")
        after = [(key, rank) for key, rank in zip(target.observed_queue, target.observed_ranks)
                 if key != target.intake_id]
        closed = replace(target, polling_pages=(), after_ns=target.finished_ns, after_pass=after,
                         after_evidence=(assigned, assigned), after_prior_sources=target.prior_sources,
                         after_dispositions=(terminal, terminal))
        self.assertEqual(self.grade(run, replace(closed, landing_evidence=(assigned, assigned))), [])
        changed = replace(closed, landing_evidence=(("pending", None), assigned))
        failures = self.grade(run, changed)
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("missing post-pass receipt without a verified effective landing", failures[0])
