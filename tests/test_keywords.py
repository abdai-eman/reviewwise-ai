import unittest
from unittest.mock import patch

from reviewwise.keywords import keyword_evidence
from reviewwise.pipeline import Extraction, analyze_reviews, make_reviews


class HybridClassificationTests(unittest.TestCase):
    def test_normalizes_matching_but_preserves_original_evidence(self):
        text = "D’Präisser sinn e bëssen héich."
        self.assertEqual(keyword_evidence(text), {text: "high_prices"})

    def test_defers_negation_expectations_and_questions(self):
        for text in (
            "De Kaffi war net kal.",
            "Ech hat et erwaart. De Kaffi war kal.",
            "De Kaffi war kal?",
            "„Der Kaffee war kalt!“",
            "The cold coffee was perfect.",
        ):
            with self.subTest(text=text):
                self.assertEqual(keyword_evidence(text), {})

    def test_pipeline_corrects_adds_and_preserves_evidence_from_cache(self):
        reviews = make_reviews([
            "De Service war gutt mee e bësse lues.",
            "Mir hu laang gewaart an de Kaffi war kal.",
            "Ze deier fir e Kaffi.",
        ])
        ai_results = [
            Extraction(
                positives=["De Service war gutt"],
                complaints=[{"category": "cold_coffee", "quote": "e bësse lues."}],
            ),
            Extraction(
                positives=[],
                complaints=[{"category": "slow_service", "quote": "Mir hu laang gewaart"}],
            ),
            Extraction(positives=[], complaints=[]),
        ]
        cache = {}
        with patch("reviewwise.pipeline.local_client"), patch(
            "reviewwise.pipeline.require_model", return_value="test-digest"
        ), patch("reviewwise.pipeline.extract_group") as extract:
            extract.side_effect = lambda client, group, *args: {
                item.number: ai_results[item.number - 1] for item in group
            }
            hybrid = analyze_reviews(reviews, cache=cache)
            model = analyze_reviews(reviews, cache=cache, hybrid=False)
            self.assertEqual(extract.call_count, 3)

        def categories(result):
            return [
                {item.category for item in entry.extraction.complaints}
                for entry in result.analyses
            ]

        self.assertEqual(categories(hybrid), [
            {"slow_service"}, {"slow_service", "cold_coffee"}, {"high_prices"},
        ])
        self.assertEqual(categories(model), [{"cold_coffee"}, {"slow_service"}, set()])
        self.assertEqual(hybrid.analyses[0].extraction.positives, ["De Service war gutt"])
        self.assertEqual(model.reused_reviews, 3)


if __name__ == "__main__":
    unittest.main()
