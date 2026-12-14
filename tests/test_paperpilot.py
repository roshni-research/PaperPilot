import unittest
from unittest.mock import patch
from pathlib import Path
from src.qa import answer_question, ABSTENTION_PHRASE
from src.schemas import PaperAnalysis
from src.comparator import load_analyses
from src.report_gen import generate_report

class TestPaperPilot(unittest.TestCase):
    @patch("src.qa.generate_text", return_value=ABSTENTION_PHRASE)
    def test_qa_abstains_on_out_of_scope(self, _mock_gen):
        res = answer_question("What were Tesla quarterly revenue figures in 2025?")
        self.assertTrue(res["abstained"])

    def test_cached_analyses_validate_schema(self):
        analyses = load_analyses()
        self.assertGreaterEqual(len(analyses), 1)
        self.assertIsInstance(analyses[0], PaperAnalysis)

    def test_pdf_report_generates(self):
        analyses = load_analyses()
        out = generate_report(analyses=analyses, output_name="test_paperpilot_report.pdf")
        self.assertTrue(Path(out).exists())
        self.assertGreater(Path(out).stat().st_size, 1000)
        Path(out).unlink(missing_ok=True)

if __name__ == "__main__":
    unittest.main()
