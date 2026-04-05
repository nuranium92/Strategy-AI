import re
from docx import Document


def load_text(doc_path: str) -> str:
    doc = Document(doc_path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def extract_sections(text: str) -> str:
    lines = text.split("\n")
    start_line = None
    end_line = None

    for i, line in enumerate(lines):
        if "1." in line and "xülasə" in line.lower():
            start_line = i
        if start_line and "8." in line:
            end_line = i
            break

    if start_line is None:
        return text

    selected = lines[start_line:end_line] if end_line else lines[start_line:]
    return "\n".join(selected)


def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def build_chunks(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def get_chunks(doc_path: str) -> list[str]:
    raw_text = load_text(doc_path)
    sections_text = extract_sections(raw_text)
    cleaned = clean_text(sections_text)
    chunks = build_chunks(cleaned)
    return chunks