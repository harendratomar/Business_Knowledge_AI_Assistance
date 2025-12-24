# ingestion/ingest.py

import os
import json

from ingestion.extractors.pdf_extractor import extract_text_from_pdf
from ingestion.extractors.docx_extractor import extract_text_from_docx
from ingestion.extractors.txt_extractor import extract_text_from_txt
from ingestion.cleaner import clean_text
from ingestion.validator import validate_text

def ingest_document(file_path: str, domain: str):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        raw_text = extract_text_from_pdf(file_path)
    elif ext == ".docx":
        raw_text = extract_text_from_docx(file_path)
    elif ext == ".txt":
        raw_text = extract_text_from_txt(file_path)
    else:
        raise ValueError("Unsupported file type")

    cleaned = clean_text(raw_text)

    if not validate_text(cleaned):
        raise ValueError("Document validation failed")

    output = {
        "source_file": os.path.basename(file_path),
        "domain": domain,
        "language": "English",
        "clean_text": cleaned
    }

    output_path = f"data/processed/{os.path.basename(file_path)}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"✅ Ingested: {output_path}")
