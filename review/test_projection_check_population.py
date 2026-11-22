"""Run from the repo root with python -m unittest review.test_projection_check_population."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from packages.spine.tests import test_projection_honesty as projection


EXERCISE_STATE = "fictional_exercise_acknowledged"


def replacement_migration(keyword):
    """Extend the existing constraint, preserving its name as migration 0070 does."""
    current = projection.lexicon.registry_words("spine.delivery_projections", "state")
    literals = ", ".join(repr(state) for state in sorted(current | {EXERCISE_STATE}))
    return f"""
ALTER TABLE spine.delivery_projections DROP CONSTRAINT delivery_projections_state_check;
ALTER TABLE spine.delivery_projections ADD CONSTRAINT delivery_projections_state_check
    {keyword} (state IN ({literals}));
"""


class ProjectionCheckPopulation(unittest.TestCase):
    def test_an_admitted_literal_needs_evidence_in_both_sql_spellings(self):
        # PostgreSQL treats these two unquoted CHECK keywords identically.
        # Neither migration adds an evidence assignment or lexicon key.
        for keyword in ("CHECK", "check"):
            with self.subTest(keyword=keyword), tempfile.TemporaryDirectory() as temporary:
                migrations = Path(temporary)
                for source in projection.lexicon.MIGRATIONS.glob("*.sql"):
                    (migrations / source.name).symlink_to(source)
                (migrations / "9999_projection_exercise.sql").write_text(replacement_migration(keyword))
                with patch.object(projection.lexicon, "MIGRATIONS", migrations):
                    with self.assertRaisesRegex(AssertionError, EXERCISE_STATE):
                        projection.ProjectionHonesty().assert_total()
