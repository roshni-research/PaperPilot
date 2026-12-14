from src.config import TOP_K_DEFAULT
from src.vector_store import search_chunks
from src.llm_client import generate_text

ABSTENTION_PHRASE = "Insufficient evidence in the uploaded papers to answer this question."
MIN_RELEVANCE_SCORE = 0.22

SYSTEM_PROMPT = (
    "You are PaperPilot, a strict evidence-grounded research assistant. "
    "Answer ONLY using the provided context chunks. "
    "Every claim must cite its source inline as [filename, p. page_number]. "
    f"If the provided context does not contain enough evidence to answer accurately, respond strictly with: {ABSTENTION_PHRASE} "
    "Do not use outside knowledge or guess."
)

def answer_question(question: str, top_k: int = TOP_K_DEFAULT, paper_ids: list[str] = None) -> dict:
    q = (question or "").strip()
    if not q:
        return {"answer": ABSTENTION_PHRASE, "citations": [], "abstained": True, "chunks": []}
    chunks = search_chunks(q, top_k=top_k, paper_ids=paper_ids)
    if not chunks or max(c.get("score", 0.0) for c in chunks) < MIN_RELEVANCE_SCORE:
        return {"answer": ABSTENTION_PHRASE, "citations": [], "abstained": True, "chunks": chunks}
    ctx_blocks = []
    citations = []
    for c in chunks:
        cite_label = f"{c['filename']}, p. {c['page_number']}"
        citations.append({"filename": c["filename"], "title": c["title"], "page_number": c["page_number"], "section": c["section"], "score": round(float(c.get("score", 0.0)), 4), "chunk_id": c["chunk_id"]})
        ctx_blocks.append(f"[{cite_label} - Section: {c['section']}] {c['text']}")
    prompt = f"Question: {q}\n\nRetrieved Context:\n" + "\n\n".join(ctx_blocks)
    try:
        ans = generate_text(prompt=prompt, system_instruction=SYSTEM_PROMPT, temperature=0.1, json_mode=False)
    except Exception as exc:
        top_c = chunks[0]
        ans = f"LLM unavailable ({exc}). Closest retrieved passage [{top_c['filename']}, p. {top_c['page_number']}]: {top_c['text'][:450]}..."
    abstained = ABSTENTION_PHRASE.lower() in ans.lower()
    return {"answer": ans, "citations": citations, "abstained": abstained, "chunks": chunks}
