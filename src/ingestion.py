import hashlib, json, re
from pathlib import Path
import pymupdf
from src.config import RAW_DATA_DIR, PARSED_DIR, MIN_TEXT_CHARS_PER_PAGE

SECTION_PATTERNS = [
    ("Abstract", re.compile(r"\s*abstract\b", re.I)),
    ("Introduction", re.compile(r"\s*(?:1\.?\s*)?introduction\b", re.I)),
    ("Related Work", re.compile(r"\s*(?:\d+\.?\s*)?related\s+work\b", re.I)),
    ("Method", re.compile(r"\s*(?:\d+\.?\s*)?(?:method|methodology|approach|architecture|model)\b", re.I)),
    ("Experiments", re.compile(r"\s*(?:\d+\.?\s*)?(?:experiment|experiments|experimental\s+setup|evaluation)\b", re.I)),
    ("Results", re.compile(r"\s*(?:\d+\.?\s*)?results\b", re.I)),
    ("Discussion", re.compile(r"\s*(?:\d+\.?\s*)?(?:discussion|analysis|limitations)\b", re.I)),
    ("Conclusion", re.compile(r"\s*(?:\d+\.?\s*)?conclusions?\b", re.I)),
    ("References", re.compile(r"\s*(?:\d+\.?\s*)?references\b", re.I)),
]

def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]

def _detect_section(text: str, current_section: str) -> str:
    for line in text.splitlines()[:8]:
        clean = line.strip()
        if 2 <= len(clean) <= 70:
            for sec_name, pat in SECTION_PATTERNS:
                if pat.match(clean):
                    return sec_name
    return current_section

def _try_ocr_page(page) -> str:
    try:
        import io
        from PIL import Image
        import pytesseract
        pix = page.get_pixmap(dpi=200)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        return pytesseract.image_to_string(img).strip()
    except Exception:
        return ""

def parse_pdf(pdf_path: Path, force: bool = False) -> dict:
    PARSED_DIR.mkdir(parents=True, exist_ok=True)
    fhash = _file_hash(pdf_path)
    paper_id = f"{pdf_path.stem}_{fhash}"
    out_file = PARSED_DIR / f"{paper_id}.json"
    if out_file.exists() and not force:
        return json.loads(out_file.read_text(encoding="utf-8"))
    doc = pymupdf.open(pdf_path)
    meta_title = (doc.metadata or {}).get("title", "").strip()
    pages, current_section, ocr_pages = [], "Body", 0
    for idx in range(len(doc)):
        page = doc[idx]
        raw_text = page.get_text("text").strip()
        used_ocr = False
        if len(raw_text) < MIN_TEXT_CHARS_PER_PAGE:
            ocr_text = _try_ocr_page(page)
            if ocr_text:
                raw_text, used_ocr = ocr_text, True
                ocr_pages += 1
        current_section = _detect_section(raw_text, current_section)
        pages.append({"page_number": idx + 1, "section": current_section, "text": raw_text, "char_count": len(raw_text), "used_ocr": used_ocr})
    doc.close()
    title = meta_title if len(meta_title) > 3 else pdf_path.stem.replace("_", " ").title()
    payload = {"paper_id": paper_id, "filename": pdf_path.name, "title": title, "num_pages": len(pages), "ocr_pages": ocr_pages, "pages": pages}
    out_file.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload

def ingest_all_pdfs(raw_dir: Path = RAW_DATA_DIR, force: bool = False) -> list[dict]:
    raw_dir.mkdir(parents=True, exist_ok=True)
    return [parse_pdf(p, force=force) for p in sorted(raw_dir.glob("*.pdf"))]
