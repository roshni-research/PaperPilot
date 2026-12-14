import json
from pathlib import Path
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from src.config import INDEX_DIR, EMBEDDING_MODEL, TOP_K_DEFAULT

_MODEL_CACHE = {}

def _get_model(model_name: str = EMBEDDING_MODEL) -> SentenceTransformer:
    if model_name not in _MODEL_CACHE:
        _MODEL_CACHE[model_name] = SentenceTransformer(model_name)
    return _MODEL_CACHE[model_name]

def build_and_save_index(chunks: list[dict], index_dir: Path = INDEX_DIR, model_name: str = EMBEDDING_MODEL) -> tuple[faiss.Index, list[dict]]:
    index_dir.mkdir(parents=True, exist_ok=True)
    if not chunks:
        raise ValueError("No chunks provided to build vector index.")
    model = _get_model(model_name)
    texts = [c["text"] for c in chunks]
    emb = model.encode(texts, batch_size=32, show_progress_bar=False, normalize_embeddings=True)
    vecs = np.asarray(emb, dtype="float32")
    dim = vecs.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(vecs)
    faiss.write_index(index, str(index_dir / "paperpilot.faiss"))
    (index_dir / "chunks.json").write_text(json.dumps(chunks, indent=2, ensure_ascii=False), encoding="utf-8")
    return index, chunks

def load_index(index_dir: Path = INDEX_DIR) -> tuple[faiss.Index, list[dict]]:
    idx_path = index_dir / "paperpilot.faiss"
    ch_path = index_dir / "chunks.json"
    if not idx_path.exists() or not ch_path.exists():
        raise FileNotFoundError("FAISS index not built yet.")
    return faiss.read_index(str(idx_path)), json.loads(ch_path.read_text(encoding="utf-8"))

def search_chunks(query: str, top_k: int = TOP_K_DEFAULT, paper_ids: list[str] | None = None, index_dir: Path = INDEX_DIR, model_name: str = EMBEDDING_MODEL) -> list[dict]:
    index, chunks = load_index(index_dir)
    model = _get_model(model_name)
    q_vec = np.asarray(model.encode([query], normalize_embeddings=True), dtype="float32")
    search_k = min(len(chunks), max(top_k * 5, top_k)) if paper_ids else min(len(chunks), top_k)
    scores, indices = index.search(q_vec, search_k)
    allowed = set(paper_ids) if paper_ids else None
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(chunks):
            continue
        item = dict(chunks[idx])
        if allowed and item["paper_id"] not in allowed:
            continue
        item["score"] = float(score)
        results.append(item)
        if len(results) >= top_k:
            break
    return results
