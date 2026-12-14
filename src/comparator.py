import json
from pathlib import Path
from src.config import ANALYSES_DIR
from src.llm_client import generate_text
from src.schemas import PaperAnalysis, PaperComparison, ResearchSynthesis

COMP_SYSTEM_PROMPT = (
    "You are PaperPilot, a rigorous research synthesis engine. "
    "Compare and synthesize ONLY from the provided structured paper analyses. "
    "Return valid JSON matching the requested schema. Keep claims grounded in the provided analyses and cite paper filenames/titles."
)

def _strip_fences(raw: str) -> str:
    cleaned = (raw or "").strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
    return cleaned.strip()

def load_analyses(paper_ids: list[str] | None = None) -> list[PaperAnalysis]:
    items = []
    for p in sorted(Path(ANALYSES_DIR).glob("*.json")):
        obj = PaperAnalysis.model_validate_json(p.read_text(encoding="utf-8"))
        if not paper_ids or obj.paper_id in paper_ids or obj.filename in paper_ids:
            items.append(obj)
    return items

def compare_papers(paper_ids: list[str] | None = None) -> PaperComparison:
    analyses = load_analyses(paper_ids)
    if len(analyses) < 2:
        raise ValueError("At least two analyzed papers are required for comparison.")
    payload = [a.model_dump() for a in analyses]
    schema_hint = json.dumps(PaperComparison.model_json_schema(), indent=2)
    prompt = (
        "Compare these research papers across key dimensions (Core Problem, Retrieval and Generation Approach, Models and Datasets, Key Results, Limitations and Future Work) and write an executive summary.\n"
        "Return ONLY valid JSON matching the schema.\n\n"
        f"JSON Schema:\n{schema_hint}\n\nAnalyses:\n{json.dumps(payload, indent=2)}"
    )
    raw = generate_text(prompt=prompt, system_instruction=COMP_SYSTEM_PROMPT, temperature=0.1, json_mode=True)
    data = json.loads(_strip_fences(raw))
    data.setdefault("paper_titles", [a.title for a in analyses])
    return PaperComparison.model_validate(data)

def synthesize_research(paper_ids: list[str] | None = None) -> ResearchSynthesis:
    analyses = load_analyses(paper_ids)
    if not analyses:
        raise ValueError("No analyzed papers available for synthesis.")
    payload = [a.model_dump() for a in analyses]
    schema_hint = json.dumps(ResearchSynthesis.model_json_schema(), indent=2)
    prompt = (
        "Synthesize cross-paper themes, trade-offs and contradictions, research gaps, source-supported observations, and clearly labeled AI-generated research directions from these analyses.\n"
        "Return ONLY valid JSON matching the schema.\n\n"
        f"JSON Schema:\n{schema_hint}\n\nAnalyses:\n{json.dumps(payload, indent=2)}"
    )
    raw = generate_text(prompt=prompt, system_instruction=COMP_SYSTEM_PROMPT, temperature=0.15, json_mode=True)
    data = json.loads(_strip_fences(raw))
    return ResearchSynthesis.model_validate(data)
