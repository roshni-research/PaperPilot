from pathlib import Path
import streamlit as st
import src.config as cfg
import src.ingestion as ing_mod
import src.chunking as chunk_mod
import src.vector_store as vs_mod
from src.qa import answer_question
from src.analyzer import analyze_paper, analyze_all_papers
from src.comparator import load_analyses, compare_papers, synthesize_research
from src.report_gen import generate_report

st.set_page_config(page_title="PaperPilot", layout="wide")
st.title("PaperPilot")
st.caption("Evidence-grounded research paper Q and A, extraction, comparison, and PDF reporting.")

raw_dir = Path(getattr(cfg, "RAW_DIR", "data/raw"))
parsed_dir = Path(getattr(cfg, "PARSED_DIR", "data/processed/parsed"))
analyses_dir = Path(getattr(cfg, "ANALYSES_DIR", "data/processed/analyses"))
index_dir = Path(getattr(cfg, "INDEX_DIR", "data/index"))
for d in (raw_dir, parsed_dir, analyses_dir, index_dir):
    d.mkdir(parents=True, exist_ok=True)

if "qa_history" not in st.session_state:
    st.session_state.qa_history = []

def run_ingest_and_index() -> None:
    if hasattr(ing_mod, "ingest_pdfs"):
        ing_mod.ingest_pdfs(raw_dir, parsed_dir)
    elif hasattr(ing_mod, "run_ingestion"):
        ing_mod.run_ingestion()
    if hasattr(chunk_mod, "build_chunks"):
        chunks = chunk_mod.build_chunks(parsed_dir)
        if hasattr(vs_mod, "build_vector_store"):
            vs_mod.build_vector_store(chunks, index_dir)
        elif hasattr(vs_mod, "create_index"):
            vs_mod.create_index(chunks)

with st.sidebar:
    st.header("Corpus and Pipeline")
    pdfs = sorted(raw_dir.glob("*.pdf"))
    st.write(f"PDFs: **{len(pdfs)}** - Parsed: **{len(list(parsed_dir.glob('*.json')))}** - Analyses: **{len(list(analyses_dir.glob('*.json')))}**")
    uploaded = st.file_uploader("Upload research PDFs", type=["pdf"], accept_multiple_files=True)
    if uploaded:
        for uf in uploaded:
            (raw_dir / uf.name).write_bytes(uf.getbuffer())
        st.success(f"Saved {len(uploaded)} PDF(s)")
    if st.button("Rebuild Index", use_container_width=True):
        with st.spinner("Rebuilding index..."):
            run_ingest_and_index()
        st.rerun()
    if st.button("Analyze All Papers", use_container_width=True):
        with st.spinner("Analyzing papers..."):
            analyze_all_papers()
        st.rerun()

paper_choices = [p.name for p in sorted(raw_dir.glob("*.pdf"))]
tab1, tab2, tab3, tab4 = st.tabs(["Evidence Q and A", "Paper Analysis", "Comparison and Synthesis", "PDF Report"])

with tab1:
    st.subheader("Ask Questions Grounded in Uploaded Papers")
    sel_f = st.multiselect("Filter by paper", options=paper_choices, default=[])
    top_k = st.slider("Top-K chunks", min_value=2, max_value=10, value=int(getattr(cfg, "TOP_K_DEFAULT", 5)))
    q = st.text_input("Question", placeholder="e.g., How does Self-RAG use reflection tokens?")
    if st.button("Run Q and A", type="primary"):
        if not q.strip():
            st.warning("Enter a question first.")
        else:
            with st.spinner("Searching and answering..."):
                res = answer_question(q.strip(), top_k=top_k, paper_ids=sel_f or None)
            st.warning(res["answer"]) if res.get("abstained") else st.markdown(res["answer"])
            if res.get("citations"):
                st.dataframe(res["citations"], use_container_width=True)
            st.session_state.qa_history.insert(0, {"question": q.strip(), "answer": res["answer"]})
    for item in st.session_state.qa_history:
        st.markdown(f"**Q:** {item['question']} - **A:** {item['answer']}")

with tab2:
    st.subheader("Individual Structured Paper Analysis")
    if paper_choices:
        target_pdf = st.selectbox("Select paper", options=paper_choices)
        refresh = st.checkbox("Force re-analysis", value=False)
        if st.button("Analyze Selected Paper", type="primary"):
            with st.spinner(f"Analyzing {target_pdf}..."):
                a = analyze_paper(target_pdf, force_refresh=refresh)
            st.session_state["last_analysis"] = a.model_dump()
        data = st.session_state.get("last_analysis") or (load_analyses([target_pdf])[0].model_dump() if load_analyses([target_pdf]) else None)
        if data:
            st.markdown(f"### {data.get('title', target_pdf)}")
            st.markdown(f"**Problem and Motivation:** {data.get('research_problem_and_motivation', '')}")
            st.markdown(f"**Proposed Methodology:** {data.get('proposed_methodology', '')}")
            st.markdown(f"**Experimental Setup:** {data.get('experimental_setup', '')}")
            for lbl, k in [("Main Objectives", "main_objectives"), ("Models, Algorithms and Datasets", "models_algorithms_datasets"), ("Key Findings and Results", "key_findings_and_results"), ("Limitations and Future Directions", "limitations_and_future_directions"), ("Main Contributions and Novelty", "main_contributions_and_novelty")]:
                st.markdown(f"**{lbl}:**")
                for it in data.get(k, []):
                    st.markdown(f"- {it}")

with tab3:
    st.subheader("Multi-Paper Comparison and Research Synthesis")
    comp_sel = st.multiselect("Select 2 or more papers", options=paper_choices, default=paper_choices)
    if st.button("Generate Comparison and Synthesis", type="primary"):
        if len(comp_sel) < 2:
            st.warning("Select at least two papers.")
        else:
            with st.spinner("Comparing and synthesizing..."):
                analyzed = [analyze_paper(fn) for fn in comp_sel]
                comp = compare_papers([x.paper_id for x in analyzed])
                syn = synthesize_research([x.paper_id for x in analyzed])
            st.session_state["comp_data"] = comp.model_dump()
            st.session_state["syn_data"] = syn.model_dump()
    if "comp_data" in st.session_state:
        cd = st.session_state["comp_data"]
        st.write(cd.get("executive_summary", ""))
        rows_flat = [{**{"Dimension": r.get("dimension", "")}, **r.get("per_paper", {})} for r in cd.get("rows", [])]
        if rows_flat:
            st.dataframe(rows_flat, use_container_width=True)
    if "syn_data" in st.session_state:
        sd = st.session_state["syn_data"]
        for lbl, k in [("Common Themes", "common_themes"), ("Contradictory Findings", "contradictory_findings"), ("Research Gaps", "research_gaps"), ("Source-Supported Observations", "source_supported_observations"), ("AI-Generated Research Directions", "ai_generated_research_directions")]:
            st.markdown(f"**{lbl}:**")
            for it in sd.get(k, []):
                st.markdown(f"- {it}")

with tab4:
    st.subheader("Export PDF Research Report")
    inc_qa = st.checkbox("Include session Q and A log", value=True)
    if st.button("Build PDF Report", type="primary"):
        with st.spinner("Rendering PDF..."):
            analyses = load_analyses() or analyze_all_papers()
            comp = compare_papers([a.paper_id for a in analyses]) if len(analyses) >= 2 else None
            syn = synthesize_research([a.paper_id for a in analyses]) if analyses else None
            p_out = generate_report(analyses=analyses, comparison=comp, synthesis=syn, qa_history=st.session_state.qa_history if inc_qa else None)
        st.session_state["pdf_out"] = str(p_out)
        st.success(f"Generated: {p_out}")
    pdf_file = Path(st.session_state.get("pdf_out", "reports/PaperPilot_Research_Report.pdf"))
    if pdf_file.exists():
        st.download_button("Download PDF Report", data=pdf_file.read_bytes(), file_name=pdf_file.name, mime="application/pdf")
