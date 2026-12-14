# PaperPilot - Research Paper Analysis Workflow

**PaperPilot** is a multi-agent research assistant prototype for ingesting academic PDFs, answering evidence-grounded questions with **strict abstention**, comparing research methodologies, and generating literature review PDFs behind a **human approval gate**.

It coordinates specialized agents and deterministic tools while recording **workflow state transitions**, **tool/error logs**, and **human approval** before exporting reports.

**Research prototype notice:** This project was built as an agentic AI workflow prototype using open-access research papers and local/mocked test evaluation. It is not a production research system.

## Features
- **Specialized multi-agent roles:** `RetrievalQAAgent`, `SynthesisAgent`, and `ReportAgent` coordinated by `AgentOrchestrator`.
- **Evidence-grounded QA & abstention** with citations and refusal when context does not support an answer.
- **Structured extraction & comparison** using **Pydantic** (`PaperAnalysis`) across papers.
- **Workflow state, tool/error logging, and human approval gate** (`approved_export`) prior to writing `reports/PaperPilot_Project_Report.pdf`.
- **Interactive Streamlit application** (`app.py`) and **GitHub Actions CI** (`.github/workflows/tests.yml`).

## Knowledge Base & Setup
- **Sample Corpus (`data/raw/`):** Open-access RAG papers such as `rag_lewis_2020.pdf`, `self_rag_asai_2023.pdf`, and `raptor_sarthi_2024.pdf` (excluded from Git).
- **Core Stack:** **Python 3.14**, **PyMuPDF (`fitz`)**, **`sentence-transformers` (`all-MiniLM-L6-v2`)**, **FAISS**, **Pydantic**, **Google GenAI SDK**, **Streamlit**, and **FPDF2**.

## Testing and Evaluation
Verified across **10 scenario tests** in `tests/eval_scenarios.py` (`Ran 10 tests in 1.860s - OK`) and automated via **GitHub Actions** (`.github/workflows/tests.yml`):

| Scenario Group | What It Verifies |
|---|---|
| **Grounded QA & Abstention** | Cited answers on supported queries; strict abstention on unsupported queries |
| **Error & Failure Logging** | Empty queries and tool runtime exceptions transition state and log errors |
| **Comparison & Empty Corpus** | Cross-paper synthesis works; missing/empty paper sets fail cleanly |
| **Human Approval Gate** | PDF export is blocked when `approved_export=False` and succeeds when `True` |
| **State & End-to-End Trace** | State transitions are logged and end-to-end synthesis + export completes |

**Important:** Automated CI runs use deterministic mocks for external API calls and gitignored local files; live runs require valid API configuration and respect quota limits.

## Installation
The project was tested locally on Windows.

1. Open **Command Prompt** in the project folder.
2. Install dependencies:
   `python -m pip install -r requirements.txt`
3. Run unit and scenario tests:
   `python -m unittest discover -s tests`
4. Run the **Streamlit** application:
   `python -m streamlit run app.py`

## Project Structure
```
PaperPilot/
|-- app.py
|-- .env.example
|-- requirements.txt
|-- README.md
|-- src/
|-- tests/
|   |-- test_paperpilot.py
|   |-- eval_scenarios.py
|-- reports/
|   |-- PaperPilot_Project_Report.pdf
|-- .github/
|   |-- workflows/
|       |-- tests.yml
```

## Limitations and Future Improvements
- Add multi-hop citation graph traversal across related papers.
- Support batch PDF upload and interactive agent/tool trace inspection in **Streamlit**.
- Add automated faithfulness evaluation checks alongside abstention logic.
- Expand live integration tests when API keys are configured.

## Acknowledgements
- Open-access RAG research authors (**Lewis et al.**, **Asai et al.**, **Sarthi et al.**).
- **FAISS**, **Sentence-Transformers**, **PyMuPDF**, **Pydantic**, **Google GenAI SDK**, **Streamlit**, and **FPDF2**.
