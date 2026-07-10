from io import BytesIO
from typing import Optional

def extract_text_from_pdf_bytes(data: bytes) -> str:
    """Try to extract text from PDF bytes using pdfplumber as preferred fallback to raw bytes."""
    try:
        import pdfplumber

        with pdfplumber.open(BytesIO(data)) as pdf:
            pages = [p.extract_text() or "" for p in pdf.pages]
        return "\n\n".join(pages).strip()
    except Exception:
        # Minimal fallback: return empty string if extraction fails
        return ""

def extract_text_from_upload(file) -> str:
    """Read UploadFile-like object and extract text if PDF, otherwise decode text files."""
    content = file.file.read()
    file.file.seek(0)
    if file.filename.lower().endswith(".pdf"):
        return extract_text_from_pdf_bytes(content)
    try:
        return content.decode("utf-8", errors="ignore")
    except Exception:
        return ""
