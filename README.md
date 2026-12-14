# FinSight - Financial Report Analysis Assistant

**FinSight** is a **Retrieval-Augmented Generation (RAG)** financial analysis application built to answer questions on company annual reports, compare financial disclosures, and generate structured analysis reports with **traceable citations**.

It retrieves relevant passages from indexed annual report PDFs and provides **cited responses**, **abstention** when supporting evidence is missing, comparative views, and an interactive **Streamlit** interface.

**Research prototype notice:** This project was developed using publicly available company annual report PDFs for educational and analytical demonstration purposes. It does not constitute financial or investment advice.

## Features
- **Evidence-grounded question answering** with traceable document citations.
- **Abstention handling** when questions are not supported by the indexed documents.
- **Cross-company comparison** across annual reports (**Infosys** and **TCS**).
- **Interactive Streamlit web application** (`finsight_app.py`) and comparative visualization (`finsight_comparison.html`).
- **Technical report generation** (`reports/FinSight_Technical_Report.pdf`).

## Knowledge Base & Indexing
- **Documents:** **Infosys** (`infosys-1.pdf`) and **TCS** (`tcs1.pdf`) annual reports placed under `data/raw/`.
- **Indexed Chunks:** **3,927** text chunks indexed in **FAISS** (`index/finsight.faiss`).
- **Embeddings & Retrieval:** `sentence-transformers` (`all-MiniLM-L6-v2`) with **PyMuPDF (`fitz`)** PDF parsing.

## Evaluation & Results
Evaluated using `tests/evaluate_rag.py` across six benchmark queries:

| Metric | Value | Notes |
|---|---:|---|
| **Hit Rate** | **1.00** | Top retrieved passages matched expected evidence |
| **MRR@3** | **1.00** | Relevant evidence ranked first within top-3 results |
| **Average Keyword Recall** | **0.8889** | Across six evaluation queries |

**Important:** Evaluation metrics reflect the tested benchmark queries over the local indexed annual reports and should be re-run whenever new documents or chunking settings are introduced.

## Installation
The application was tested locally on Windows.

1. Open **Command Prompt** in the project folder.
2. Install dependencies:
   `python -m pip install -r requirements.txt`
3. Build the index and run queries or evaluation:
   `python ingest.py`
   `python query.py`
   `python tests/evaluate_rag.py`
4. Run the **Streamlit** application:
   `python -m streamlit run finsight_app.py`

## Project Structure
```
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
- Expand evaluation beyond the initial six-query benchmark set, including more out-of-scope abstention cases.
- Improve parsing for dense multi-column financial tables and footnotes.
- Add automated regression checks for chunking and retrieval settings.
- Support additional reporting periods and companies.

## Acknowledgements
- **Infosys** and **TCS** investor-relations annual reports (`infosys-1.pdf`, `tcs1.pdf`).
- **FAISS**, **Sentence-Transformers**, **PyMuPDF**, **Streamlit**, and **FPDF2**.
