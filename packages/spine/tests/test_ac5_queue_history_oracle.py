"""An independent finite model of two displayed ranks with persistent source events."""
import itertools
import unittest
from collections import defaultdict
from dataclasses import replace

from packages.spine.tests.test_ac5_campaign_observations import collect
from tools import ac5_qualification as grader


def possible_displays():
    # Three immutable events may commit at any of six source-read/GET positions,
    # or after them all. When two outage records exist, their immutable database
    # ordering picks the winner; either ordering is possible for these fictional IDs.
    observed = defaultdict(set)
    for starts in itertools.product(range(7), repeat=3):
        for order in ((3, 1, 2), (3, 2, 1)):
            winners = [next((event for event in order if starts[event-1] <= t), 0) for t in range(6)]
            for mask in itertools.product((False, True), repeat=4):
                reads = tuple(winners[p] if present else None for p, present in zip((0, 2, 3, 5), mask))
                observed[reads].add((winners[1], winners[4]))
    return observed


class QueueHistoryOracle(unittest.TestCase):
    def test_grade_matches_joint_rank_sequences_across_two_incomplete_pages(self):
        histories = possible_displays()
        fixtures = grader.fixtures()
        targets = [f for f in fixtures if f.group == "model_refusal" and f.key.endswith(("001", "002", "003"))]
        lanes = {"ordinary": (3, 3, 3, 1), "tripwire": (1, 1, 1, 1), "lep": (3, 2, 2, 1)}
        discrepancies = []
        for fixture in targets:
            run = collect("fictional-queue-history", roster=(*fixtures[:3], fixture))
            target = run.observations[-1]
            prior = run.observations[:-1]
            facts = (("pending", None), ("outage", "fictional-a"), ("outage", "fictional-b"), target.assigned_evidence)
            ranks = lanes[fixture.priority]
            reports = {row.intake_id: row.priority for row in run.observations}
            pages = {display: sorted(((key, display if key == target.intake_id else rank)
                                     for key, rank in zip(target.observed_queue, target.observed_ranks)),
                                    key=lambda pair: pair[1]) for display in (1, 2, 3)}
            identity = (target.intake_id, target.intake_card_id, "received", False)
            for reads, winners in histories.items():
                possible = {(ranks[a], ranks[b]) for a, b in winners}
                brackets = [tuple(facts[v] if v is not None else None for v in reads[j:j+2]) for j in (0, 2)]
                for displays in itertools.product((1, 2, 3), repeat=2):
                    polls = tuple(grader.PollPage(target.arrival_ns, pages[v], brackets[i], target.prior_sources, identity)
                                  for i, v in enumerate(displays))
                    changed = replace(run, observations=(*prior, replace(target, polling_pages=polls)))
                    problems = grader.check_priority(changed, reports)
                    actual = "failed" if any("unknown order" not in p for p in problems) else "unknown" if problems else "pass"
                    expected = "failed" if displays not in possible else "pass" if len(possible) == 1 else "unknown"
                    if actual != expected:
                        discrepancies.append((fixture.priority, reads, displays, actual, expected))
        self.assertEqual(len(discrepancies), 0, discrepancies[:3])


    def test_a_private_assignment_cannot_be_backdated_to_a_different_same_kind_event(self):
        fixture = next(f for f in grader.fixtures() if f.key == "model_refusal-001")
        run = collect("fictional-same-kind", roster=(*grader.fixtures()[:3], fixture))
        row = run.observations[-1]
        terminal = (row.intake_id, row.intake_card_id, "closed_not_campus", "fictional-terminal")
        departed = [(key, rank) for key, rank in row.after_pass if key != row.intake_id]
        reports = {r.intake_id: r.priority for r in run.observations}
        for same_event in (True, False):
            with self.subTest(same_event=same_event):
                original = row.assigned_evidence if same_event else ("native_refusal", "fictional-other-pass")
                changed = replace(row, polling_pages=(), landing_evidence=(original, original),
                                  after_pass=departed, after_dispositions=(terminal, terminal))
                result = grader.check_priority(replace(run, observations=(*run.observations[:-1], changed)), reports)
                if same_event:
                    self.assertEqual(result, [])
                else:
                    self.assertTrue(any("missing post-pass receipt" in reason for reason in result), result)
