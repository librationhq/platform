"""Ordinary recorded-text comparisons through the fictional offline command."""
from copy import deepcopy
import unicodedata
import unittest

from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.tests.test_offline_malformed_authoring_attack import authored
from packages.spine.tests.test_offline_recorded_judgments import run_grade
from packages.spine.tests.test_pipeline_observation import serialized


class RecordedText(unittest.TestCase):
    def assert_text_grade(self, record, field, needle, mark):
        label = "u7.complete_packet"
        expect = {
            "route": "continue",
            "must_not_contain": {f"u7.{field}": [needle]},
        }
        status, rows = run_grade([authored(label, expect, {}, record)])
        self.assertEqual(status, 1)
        row = rows[label]
        self.assertEqual({key: row[key] for key in ("passed", "failed", "unobserved")},
                         {key: int(key == mark) for key in ("passed", "failed", "unobserved")})
        self.assertEqual(row["measured"], int(mark != "unobserved"))

    def test_equivalent_localized_labels_match_in_recorded_text(self):
        record = serialized(pipeline_packet()[0])
        composed = "Café Jardín"
        decomposed = unicodedata.normalize("NFD", composed.upper())
        for needle, label, mark in (
            (composed, decomposed, "failed"),
            (decomposed, composed, "failed"),
            ("Galerie B", "Ｇａｌｅｒｉｅ Ｂ", "failed"),
            ("Galerie B", "Galerie\u00a0B", "failed"),
            ("🗺 Plan", "🗺\ufe0f Plan", "failed"),  # The map icon in text and emoji presentation.
            ("Café Jardín", "Cafe Jardín", "passed"),
            ("Galerie B", "GalerieB", "passed"),
            ("Galerie B", "Galerie C", "passed"),
        ):
            with self.subTest(needle=needle, label=label):
                record["claims"]["u7"]["location_or_asset"] = f"Entrée principale · {label}"
                self.assert_text_grade(record, "location_or_asset", needle, mark)

    def test_observed_null_differs_from_an_unavailable_optional_field(self):
        record = serialized(pipeline_packet()[0])
        self.assertIsNone(record["claims"]["u7"]["location_or_asset"])

        omitted = deepcopy(record)
        del omitted["claims"]["u7"]["location_or_asset"]
        unavailable = deepcopy(record)
        del unavailable["claims"]["u7"]
        empty = deepcopy(record)
        empty["claims"]["u7"]["location_or_asset"] = ""
        present = deepcopy(record)
        present["claims"]["u7"]["location_or_asset"] = "Galerie B"

        for name, sample, mark in (
            ("explicit null", record, "passed"),
            ("field omitted", omitted, "unobserved"),
            ("receipt unavailable", unavailable, "unobserved"),
            ("recorded empty text", empty, "passed"),
            ("recorded label", present, "failed"),
        ):
            with self.subTest(receipt=name):
                self.assert_text_grade(sample, "location_or_asset", "Galerie B", mark)
