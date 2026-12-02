"""An authored refusal must describe a provider response the runner can receive."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from packages.spine.tests import corpus_harness as corpus
from packages.spine.tests.test_corpus import _case
from packages.spine.understand.pipeline import STEPS_WITHOUT_AN_INPUT


class UnaskedDecline(unittest.TestCase):
    def test_the_loader_rejects_a_script_for_a_step_without_a_provider_call(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            for step in STEPS_WITHOUT_AN_INPUT:
                with self.subTest(step=step):
                    case = _case(scripted_low_confidence=step)
                    (path / "ordinary.json").write_text(json.dumps({"cases": [case]}))
                    with self.assertRaises(corpus.DefectiveCase):
                        corpus.load(path)
