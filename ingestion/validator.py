# ingestion/validator.py

from langdetect import detect

def validate_text(text: str, min_length: int = 300) -> bool:
    if not text or len(text) < min_length:
        return False

    try:
        language = detect(text)
        if language != "en":
            return False
    except:
        return False

    return True
