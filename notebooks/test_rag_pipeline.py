import json
from ingestion.chunker import chunk_text
from embeddings.embedder import embed_texts
from embeddings.vector_store import VectorStore
from generation.prompt import build_prompt
from generation.answer_generator import generate_answer

# Load document
with open("data/processed/mukundresume.pdf.json", "r", encoding="utf-8") as f:
    data = json.load(f)

chunks = chunk_text(data["clean_text"])
embeddings = embed_texts(chunks)

store = VectorStore()
store.add(embeddings, chunks)

# User query
question = "What is Durga's experience with machine learning?"

query_embedding = embed_texts([question])[0]
results = store.search(query_embedding, top_k=3, min_score=0.45)

if not results:
    print("I don't know based on the provided documents.")
else:
    context_chunks = [r["text"] for r in results]
    prompt = build_prompt(context_chunks, question)
    answer = generate_answer(prompt)
    print("\n--- FINAL ANSWER ---\n")
    print(answer)
