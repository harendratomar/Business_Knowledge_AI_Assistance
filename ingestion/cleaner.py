import re
import logging

logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    """
    Clean and normalize text extracted from PDFs.
    Optimized for general documents (not just resumes).
    """
    if not text:
        return ""
    
    # Normalize whitespace (preserve paragraph breaks)
    text = re.sub(r"[ \t]+", " ", text)  # Multiple spaces/tabs to single space
    text = re.sub(r"\n{3,}", "\n\n", text)  # Multiple newlines to double newline
    
    # Fix broken hyphen words: "data- driven" → "data-driven"
    text = re.sub(r"(\w+)-\s+(\w+)", r"\1-\2", text)
    
    # Fix broken line breaks in the middle of words
    text = re.sub(r"(\w+)-\n+(\w+)", r"\1-\2", text)
    
    # Remove excessive page number patterns (but keep [Page X] markers we added)
    text = re.sub(r"\bpage\s+\d+\b(?!\])", "", text, flags=re.IGNORECASE)
    
    # Remove common PDF extraction artifacts
    # Remove standalone single characters on lines (often OCR errors)
    text = re.sub(r"^\s*[a-zA-Z]\s*$", "", text, flags=re.MULTILINE)
    
    # Remove excessive punctuation
    text = re.sub(r"[.]{3,}", "...", text)
    
    # Final whitespace normalization
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    
    return text.strip()
