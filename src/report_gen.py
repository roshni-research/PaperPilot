import re
from pathlib import Path
from fpdf import FPDF
import src.config as cfg
from src.schemas import PaperAnalysis, PaperComparison, ResearchSynthesis

def _safe_txt(val: object) -> str:
    s = str(val or "")
    replacements = {"\u2014": "-", "\u2013": "-", "\u2018": "'", "\u2019": "'", "\u201c": """, "\u201d": """, "\u2022": "*", "\u2026": "..."}
    for k, v in replacements.items():
        s = s.replace(k, v)
    s = s.encode("latin-1", errors="replace").decode("latin-1")
    s = re.sub(r"(\S{60})", r"\1 ", s)
    return s

def _mc(pdf: FPDF, h: float, text: str) -> None:
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, h, _safe_txt(text), new_x="LMARGIN", new_y="NEXT")

def _reports_dir() -> Path:
    d = getattr(cfg, "REPORTS_DIR", Path("reports"))
    out = Path(d)
    out.mkdir(parents=True, exist_ok=True)
    return out

def generate_report(analyses: list[PaperAnalysis], comparison: PaperComparison | None = None, synthesis: ResearchSynthesis | None = None, qa_history: list[dict] | None = None, output_name: str = "PaperPilot_Research_Report.pdf") -> Path:
    out_path = _reports_dir() / output_name
    pdf = FPDF()
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    _mc(pdf, 8, "PaperPilot Research Analysis and Synthesis Report")
    pdf.ln(3)
    for idx, a in enumerate(analyses, start=1):
        pdf.set_font("Helvetica", "B", 12)
        _mc(pdf, 6.5, f"{idx}. {a.title} ({a.filename})")
        pdf.set_font("Helvetica", "B", 10)
        _mc(pdf, 5.5, "Research Problem and Motivation:")
        pdf.set_font("Helvetica", "", 10)
        _mc(pdf, 5.5, a.research_problem_and_motivation)
        pdf.set_font("Helvetica", "B", 10)
        _mc(pdf, 5.5, "Proposed Methodology:")
        pdf.set_font("Helvetica", "", 10)
        _mc(pdf, 5.5, a.proposed_methodology)
        pdf.set_font("Helvetica", "B", 10)
        _mc(pdf, 5.5, "Key Findings and Results:")
        pdf.set_font("Helvetica", "", 10)
        for item in a.key_findings_and_results:
            _mc(pdf, 5.5, f"- {item}")
        pdf.set_font("Helvetica", "B", 10)
        _mc(pdf, 5.5, "Limitations and Future Directions:")
        pdf.set_font("Helvetica", "", 10)
        for item in a.limitations_and_future_directions:
            _mc(pdf, 5.5, f"- {item}")
        pdf.ln(4)
    if comparison is not None:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 13)
        _mc(pdf, 7, "Cross-Paper Comparison")
        pdf.set_font("Helvetica", "", 10)
        _mc(pdf, 5.5, comparison.executive_summary)
        pdf.ln(2)
        for row in comparison.rows:
            pdf.set_font("Helvetica", "B", 10)
            _mc(pdf, 5.5, f"Dimension: {row.dimension}")
            pdf.set_font("Helvetica", "", 10)
            for k, v in row.per_paper.items():
                _mc(pdf, 5.5, f"  * {k}: {v}")
        pdf.ln(3)
    if synthesis is not None:
        pdf.set_font("Helvetica", "B", 13)
        _mc(pdf, 7, "Research Synthesis and Gaps")
        for label, items in [("Common Themes", synthesis.common_themes), ("Contradictory Findings", synthesis.contradictory_findings), ("Research Gaps", synthesis.research_gaps), ("Source-Supported Observations", synthesis.source_supported_observations), ("AI-Generated Research Directions", synthesis.ai_generated_research_directions)]:
            pdf.set_font("Helvetica", "B", 10)
            _mc(pdf, 5.5, f"{label}:")
            pdf.set_font("Helvetica", "", 10)
            for it in items:
                _mc(pdf, 5.5, f"- {it}")
        pdf.ln(3)
    if qa_history:
        pdf.set_font("Helvetica", "B", 13)
        _mc(pdf, 7, "Evidence-Grounded Q and A Log")
        pdf.set_font("Helvetica", "", 10)
        for entry in qa_history:
            _mc(pdf, 5.5, f"Q: {entry.get('question', '')}")
            _mc(pdf, 5.5, f"A: {entry.get('answer', '')}")
            pdf.ln(2)
    pdf.output(str(out_path))
    return out_path
