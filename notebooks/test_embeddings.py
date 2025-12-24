import json
from ingestion.chunker import chunk_text
from embeddings.embedder import embed_texts
from embeddings.vector_store import VectorStore

# Load clean text
with open("data/processed/mukundresume.pdf.json", "r", encoding="utf-8") as f:
    data = json.load(f)

chunks = chunk_text(data["clean_text"])

# Embed chunks
chunk_embeddings = embed_texts(chunks)

# Store vectors
store = VectorStore()
store.add(chunk_embeddings, chunks)

# Query
query = "What are company core values?"
query_embedding = embed_texts([query])[0]

results = store.search(
    query_embedding,
    top_k=3,
    min_score=0.45
)

print("\n--- RETRIEVAL RESULT ---")

if not results:
    print("❌ No confident answer found (fallback triggered)")
else:
    for r in results:
        score = r.get("score")
        text = r.get("text")

        if score is None or text is None:
            continue

        print(f"\nScore: {score:.3f}")
        print(text[:300])
