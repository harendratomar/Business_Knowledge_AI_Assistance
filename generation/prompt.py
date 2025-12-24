def build_prompt(context_chunks: list[str], question: str) -> str:
    """
    Build a prompt for answer generation with STRICT instructions for accuracy.
    Optimized for Ollama/LLaMA models.
    """
    context = "\n\n".join([f"{chunk}" for chunk in context_chunks])

    prompt = f"""You are a document Q&A assistant. Answer the question ONLY if the answer is clearly present in the document content below.

CRITICAL RULES:
1. Read the question carefully: {question}
2. Search the document content for information that directly answers this question
3. If the answer is NOT in the document, you MUST respond with exactly: "I don't know based on the provided documents."
4. Do NOT make up answers or use information not in the document
5. Do NOT return random text from the document if it doesn't answer the question
6. Be precise and only answer if you find clear, relevant information

Document Content:
{context}

Question: {question}

Answer (ONLY from document, or "I don't know based on the provided documents." if not found):"""
    return prompt.strip()
