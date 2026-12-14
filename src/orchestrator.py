from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable
import src.comparator as comp_mod
from src.qa import answer_question
from src.report_gen import generate_report

def _default_compare(a):
    f = getattr(comp_mod, "PaperAnalysis", None)
    return f(a) if callable(f) else {"count": len(a)}

@dataclass
class WorkflowState:
    topic: str
    stage: str = "initialized"
    approved_export: bool = False
    retrieved_qa: dict[str, Any] = field(default_factory=dict)
    comparison: dict[str, Any] = field(default_factory=dict)
    report_path: str | None = None
    logs: list[dict[str, Any]] = field(default_factory=list)

    def transition(self, next_stage: str, detail: str = "") -> None:
        prev = self.stage
        self.stage = next_stage
        self.logs.append({"ts": datetime.now(timezone.utc).isoformat(), "ev": "transition", "from": prev, "to": next_stage, "detail": detail})

    def record_tool(self, agent: str, tool: str, status: str, detail: str = "") -> None:
        self.logs.append({"ts": datetime.now(timezone.utc).isoformat(), "ev": "tool", "agent": agent, "tool": tool, "status": status, "detail": detail})

class AgentOrchestrator:
    def __init__(self, tools: dict[str, Callable[..., Any]] | None = None) -> None:
        self.tools = tools or {"qa": answer_question, "load": comp_mod.load_analyses, "compare": _default_compare, "report": generate_report}

    def run_research_agent(self, state: WorkflowState, question: str) -> dict[str, Any]:
        state.transition("retrieval_qa", question)
        if not question.strip():
            state.record_tool("RetrievalQAAgent", "qa", "error", "Empty question")
            state.transition("error", "Empty question")
            return {"abstained": True, "error": "Empty question"}
        try:
            res = self.tools["qa"](question)
            state.retrieved_qa = res
            state.record_tool("RetrievalQAAgent", "qa", "ok", f"abstained={res.get('abstained')}")
            return res
        except Exception as exc:
            state.record_tool("RetrievalQAAgent", "qa", "error", str(exc))
            state.transition("error", str(exc))
            raise

    def run_synthesis_agent(self, state: WorkflowState) -> dict[str, Any]:
        state.transition("synthesis", state.topic)
        try:
            analyses = self.tools["load"]()
            if not analyses:
                state.record_tool("SynthesisAgent", "load", "error", "No analyses")
                state.transition("error", "No analyses")
                return {"error": "No analyses"}
            comp = self.tools["compare"](analyses)
            state.comparison = comp
            state.record_tool("SynthesisAgent", "compare", "ok", f"n={len(analyses)}")
            return comp
        except Exception as exc:
            state.record_tool("SynthesisAgent", "compare", "error", str(exc))
            state.transition("error", str(exc))
            raise

    def export_report_with_approval(self, state: WorkflowState, output_name: str = "synthesis_report.pdf") -> str | None:
        state.transition("awaiting_approval", output_name)
        if not state.approved_export:
            state.record_tool("ReportAgent", "report", "blocked", "Needs human approval")
            return None
        analyses = self.tools["load"]()
        if not analyses:
            state.record_tool("ReportAgent", "report", "error", "No analyses")
            state.transition("error", "No analyses")
            return None
        out = self.tools["report"](analyses=analyses, output_name=output_name)
        state.report_path = out
        state.record_tool("ReportAgent", "report", "ok", out)
        state.transition("completed", out)
        return out
