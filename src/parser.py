# src/parser.py
import os
import re
from PyPDF2 import PdfReader

def _clean_text(text: str) -> str:
    if not text:
        return ""
    # collapse whitespace and strip
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_text_from_pdf(path: str) -> str:
    text = ""
    try:
        with open(path, "rb") as f:
            reader = PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + " "
    except Exception as e:
        print(f"[parser] Error reading PDF {path}: {e}")
    return _clean_text(text)

def extract_text_from_txt(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return _clean_text(f.read())
    except Exception as e:
        print(f"[parser] Error reading TXT {path}: {e}")
        return ""

def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext == ".txt":
        return extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
