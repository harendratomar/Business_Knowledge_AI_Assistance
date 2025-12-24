import re

def extract_metadata(text: str) -> dict:
    metadata = {}

    # 🔹 Name (very first line, uppercase words)
    name_match = re.search(r"^([A-Z][A-Z ]{3,})", text)
    if name_match:
        metadata["name"] = name_match.group(1).title()

    # 🔹 Email
    email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    if email_match:
        metadata["email"] = email_match.group(0)

    # 🔹 Phone (Indian / international)
    phone_match = re.search(r"(\+?\d[\d\s-]{8,}\d)", text)
    if phone_match:
        metadata["phone"] = phone_match.group(0)

    # 🔹 Title (DATA SCIENTIST etc.)
    title_match = re.search(r"\n([A-Z ]{3,})\n", text)
    if title_match:
        metadata["title"] = title_match.group(1).title()

    return metadata
