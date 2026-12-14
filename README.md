# Financial Report Analysis Assistant

**FinSight** is a Retrieval-Augmented Generation (RAG) financial analysis prototype that answers questions on company annual reports, compares disclosures across reports, and builds structured analysis summaries with traceable citations.

It retrieves relevant passages from indexed annual report PDFs and provides cited answers, abstention when supporting evidence is missing, comparative views, and an interactive Streamlit interface.

**Research prototype notice:** This project was developed using public annual report PDFs for educational and analytical demonstration. It does not constitute financial or investment advice.

## Features
- **Evidence-grounded question answering** with traceable document citations:
  - Infosys annual report (`infosys-1.pdf`)
  - TCS annual report (`tcs1.pdf`)
- **Abstention handling** when evidence is insufficient in the indexed corpus.
- **Cross-company comparison view** (`finsight_comparison.html`).
- **Technical report export** (`reports/FinSight_Technical_Report.pdf`).
- **Interactive Streamlit web application** (`finsight_app.py`).

## Knowledge Base
- **Documents:** Infosys (`infosys-1.pdf`) and TCS (`tcs1.pdf`) annual reports in `data/raw/`
- **Indexed chunks:** 3,927
- **Vector index:** `index/finsight.faiss` (`all-MiniLM-L6-v2` + PyMuPDF)

## Evaluation and Results
Evaluated across six benchmark queries using `tests/evaluate_rag.py`.

| Metric | Value | Notes |
|---|---:|---|
| **Hit Rate** | **1.00** | Top retrieved passages matched expected evidence |
| **MRR@3** | **1.00** | Relevant evidence ranked first in top-3 |
| **Avg Keyword Recall** | **0.8889** | Across six evaluation queries |

**Important:** These results reflect the tested six-query benchmark on the local indexed annual reports. They should be independently re-run on new documents or chunk configurations and do not establish general financial forecasting accuracy.

## Installation
The application was successfully tested locally on Windows.

1. Open **Command Prompt** in the project folder.
2. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Build index, run evaluation, and launch the application:
   ```bash
   python ingest.py
   python tests/evaluate_rag.py
   python -m streamlit run finsight_app.py
   ```
4. Open `http://localhost:8501` in your browser.

## Project Structure
```text
finsight/
|-- finsight_app.py
|-- ingest.py
|-- query.py
|-- finsight_comparison.html
|-- requirements.txt
|-- README.md
|-- data/
|   |-- raw/
|-- index/
|   |-- finsight.faiss
|-- tests/
|   |-- evaluate_rag.py
|-- reports/
|   |-- FinSight_Technical_Report.pdf
```

## Limitations and Future Improvements
- Expand evaluation beyond the initial six-query set with more out-of-scope abstention tests.
- Improve extraction for dense multi-column financial tables and footnotes.
- Add automated regression tests for chunking and retrieval settings.
- Support additional reporting periods and companies.

## Acknowledgements
- **Infosys** and **TCS** investor-relations annual reports.
- **PyMuPDF** and **Sentence-Transformers**.
- **FAISS**.
- **Streamlit** and **FPDF2**.
