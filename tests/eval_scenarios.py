import unittest
from pathlib import Path
from unittest.mock import patch
from src.orchestrator import AgentOrchestrator, WorkflowState
from src.qa import ABSTENTION_PHRASE
from src.schemas import PaperAnalysis

def _p(t):
    return PaperAnalysis.model_construct(paper_id=t, filename=f"{t}.pdf", title=t, authors=["A"], year=2024, research_problem_and_motivation="P", proposed_methodology="M", experimental_setup="E", key_findings=["F"], limitations=["L"])

class TestAgenticScenarios(unittest.TestCase):
    def setUp(self):
        self.o = AgentOrchestrator()

    @patch("src.qa.generate_text", return_value="Grounded [p. 1].")
    def test_01_grounded(self, _m):
        s = WorkflowState("RAG")
        self.assertFalse(self.o.run_research_agent(s, "Q?")["abstained"])

    @patch("src.qa.generate_text", return_value=ABSTENTION_PHRASE)
    def test_02_abstain(self, _m):
        s = WorkflowState("RAG")
        self.assertTrue(self.o.run_research_agent(s, "OOS?")["abstained"])

    def test_03_empty(self):
        s = WorkflowState("RAG")
        self.o.run_research_agent(s, " ")
        self.assertEqual(s.stage, "error")

    def test_04_tool_err(self):
        o = AgentOrchestrator({"qa": lambda _q: (_ for _ in ()).throw(RuntimeError("x"))})
        s = WorkflowState("RAG")
        with self.assertRaises(RuntimeError): o.run_research_agent(s, "q")
        self.assertTrue(any(e.get("status") == "error" for e in s.logs))

    def test_05_compare(self):
        o = AgentOrchestrator({"load": lambda: [_p("1"), _p("2")], "compare": lambda a: {"n": len(a)}})
        self.assertEqual(o.run_synthesis_agent(WorkflowState("C"))["n"], 2)

    def test_06_no_papers(self):
        o = AgentOrchestrator({"load": lambda: []})
        s = WorkflowState("C")
        o.run_synthesis_agent(s)
        self.assertEqual(s.stage, "error")

    def test_07_blocked(self):
        s = WorkflowState("R", approved_export=False)
        self.assertIsNone(self.o.export_report_with_approval(s, "b.pdf"))
        self.assertEqual(s.stage, "awaiting_approval")

    def test_08_approved(self):
        def rep(**kw): p = kw.get("output_name", "ok_eval.pdf"); Path(p).write_bytes(b"PDF"); return p
        o = AgentOrchestrator({"load": lambda: [_p("1")], "report": rep})
        s = WorkflowState("R", approved_export=True)
        out = o.export_report_with_approval(s, "ok_eval.pdf")
        self.assertEqual(s.stage, "completed")
        if out: Path(out).unlink(missing_ok=True)

    def test_09_trans(self):
        s = WorkflowState("T")
        s.transition("s2", "go")
        self.assertEqual(s.logs[-1]["to"], "s2")

    def test_10_e2e(self):
        def rep(**kw): p = kw.get("output_name", "e2e_eval.pdf"); Path(p).write_bytes(b"PDF"); return p
        o = AgentOrchestrator({"load": lambda: [_p("1")], "compare": lambda a: {"n": len(a)}, "report": rep})
        s = WorkflowState("E", approved_export=True)
        o.run_synthesis_agent(s)
        out = o.export_report_with_approval(s, "e2e_eval.pdf")
        self.assertEqual(s.stage, "completed")
        if out: Path(out).unlink(missing_ok=True)

if __name__ == "__main__":
    unittest.main()
