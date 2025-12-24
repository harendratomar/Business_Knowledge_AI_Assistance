import json
from ingestion.chunker import chunk_text

with open("data/processed/mukundresume.pdf.json", "r", encoding="utf-8") as f:
    data = json.load(f)

chunks = chunk_text(data["clean_text"])

print(f"Total chunks: {len(chunks)}\n")

for i, chunk in enumerate(chunks[:2]):
    print(f"--- Chunk {i+1} ---")
    print(chunk[:500])
