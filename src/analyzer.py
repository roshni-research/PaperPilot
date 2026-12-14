import json
from pathlib import Path
import src.chunking as chunking_mod
from src.config import ANALYSES_DIR, PARSED_DIR
from src.llm_client import generate_text
from src.schemas import PaperAnalysis

PRIORITY_SECTIONS = {"abstract", "introduction", "method", "methodology", "approach", "experiments", "results", "evaluation", "conclusion", "conclusions", "limitations", "discussion"}

ANALYZER_SYSTEM_PROMPT = (
    "You are PaperPilot, an academic research paper analyst. "
    "Extract a structured analysis ONLY from the provided paper excerpts. "
    "Return valid JSON matching the requested schema. "
    "Ground claims with inline citations like [filename, p. page_number] where possible, and do not invent metrics or facts not present in the excerpts."
)

def _load_parsed_papers() -> list[dict]:
    papers = []
    for p in sorted(Path(PARSED_DIR).glob("*.json")):
        papers.append(json.loads(p.read_text(encoding="utf-8")))
    return papers

def _chunks_for_paper(paper: dict) -> list[dict]:
    fname = paper.get("filename", "")
    pid = paper.get("paper_id", "")
    if hasattr(chunking_mod, "build_chunks") and callable(chunking_mod.build_chunks):
        all_chunks = chunking_mod.build_chunks(Path(PARSED_DIR))
        matched = [c for c in all_chunks if c.get("filename") == fname or c.get("paper_id") == pid]
        if matched:
            return matched
    out = []
    for idx, pg in enumerate(paper.get("pages", [])):
        txt = (pg.get("text") or "").strip()
        if txt:
            out.append({"filename": fname or "unknown.pdf", "page_number": pg.get("page_number", idx + 1), "section": pg.get("section", "body"), "text": txt})
    return out

def _select_excerpts(paper_chunks: list[dict], max_chars: int = 24000) -> str:
    prio = [c for c in paper_chunks if any(k in (c.get("section") or "").lower() for k in PRIORITY_SECTIONS)]
    other = [c for c in paper_chunks if c not in prio]
    ordered = prio + other
    parts = []
    total = 0
    for c in ordered:
        block = f"[{c['filename']}, p. {c['page_number']} - {c['section']}] {c['text']}"
        if total + len(block) > max_chars:
            break
        parts.append(block)
        total += len(block)
    return "\n\n".join(parts)

def analyze_paper(filename: str, force_refresh: bool = False) -> PaperAnalysis:
    Path(ANALYSES_DIR).mkdir(parents=True, exist_ok=True)
    papers = _load_parsed_papers()
    target = next((p for p in papers if p.get("filename") == filename or p.get("paper_id") == filename), None)
    if target is None:
        raise FileNotFoundError(f"Parsed paper not found for {filename}")
    paper_id = target["paper_id"]
    cache_path = Path(ANALYSES_DIR) / f"{paper_id}.json"
    if cache_path.exists() and not force_refresh:
        return PaperAnalysis.model_validate_json(cache_path.read_text(encoding="utf-8"))
    all_chunks = _chunks_for_paper(target)
    excerpts = _select_excerpts(all_chunks)
    schema_hint = json.dumps(PaperAnalysis.model_json_schema(), indent=2)
    prompt = (
        f"Analyze this paper and return ONLY a JSON object matching the schema.\n"
        f"paper_id: {paper_id}\nfilename: {target['filename']}\ntitle: {target.get('title', target['filename'])}\n\n"
        f"JSON Schema:\n{schema_hint}\n\nExcerpts:\n{excerpts}"
    )
    raw = generate_text(prompt=prompt, system_instruction=ANALYZER_SYSTEM_PROMPT, temperature=0.1, json_mode=True)
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
    data = json.loads(cleaned.strip())
    data.setdefault("paper_id", paper_id)
    data.setdefault("filename", target["filename"])
    data.setdefault("title", target.get("title", target["filename"]))
    analysis = PaperAnalysis.model_validate(data)
    cache_path.write_text(analysis.model_dump_json(indent=2), encoding="utf-8")
    return analysis

def analyze_all_papers(force_refresh: bool = False) -> list[PaperAnalysis]:
    papers = _load_parsed_papers()
    return [analyze_paper(p["filename"], force_refresh=force_refresh) for p in papers]
