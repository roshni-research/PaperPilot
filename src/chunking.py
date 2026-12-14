import json
from pathlib import Path
from src.config import PARSED_DIR, CHUNK_SIZE, CHUNK_OVERLAP

def chunk_parsed_doc(doc: dict, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[dict]:
    chunks = []
    step = max(1, chunk_size - overlap)
    for p in doc.get("pages", []):
        text = " ".join((p.get("text") or "").split())
        if not text:
            continue
        page_num = p["page_number"]
        section = p.get("section", "Body")
        idx, part = 0, 0
        while idx < len(text):
            piece = text[idx : idx + chunk_size].strip()
            if piece:
                chunks.append({"chunk_id": f"{doc['paper_id']}_p{page_num}_c{part}", "paper_id": doc["paper_id"], "filename": doc["filename"], "title": doc["title"], "page_number": page_num, "section": section, "text": piece})
                part += 1
            idx += step
    return chunks

def build_chunks(parsed_dir: Path = PARSED_DIR) -> list[dict]:
    all_chunks = []
    for f in sorted(parsed_dir.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        all_chunks.extend(chunk_parsed_doc(doc))
    return all_chunks
