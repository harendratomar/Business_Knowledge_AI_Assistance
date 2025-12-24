from ingestion.chunker import chunk_text
from embeddings.embedder import embed_texts
from embeddings.vector_store import VectorStore
from generation.prompt import build_prompt
from generation.answer_generator import generate_answer
import logging

logger = logging.getLogger(__name__)

# In-memory vector store for document embeddings
vector_store = VectorStore()

def ingest_document(clean_text: str):
    """
    Ingest a document by chunking, embedding, and storing in vector store.
    Optimized for large documents (1000+ pages).
    """
    logger.info("Starting document ingestion...")
    
    # Chunk the document with optimized parameters for large documents
    chunks = chunk_text(clean_text)
    logger.info(f"Document chunked into {len(chunks)} chunks")
    
    # Generate embeddings for all chunks
    logger.info("Generating embeddings...")
    embeddings = embed_texts(chunks)
    logger.info(f"Generated {len(embeddings)} embeddings")
    
    # Add to vector store
    vector_store.add(embeddings, chunks)
    logger.info("Document ingested successfully")

def answer_question(question: str):
    """
    Answer a question based on the ingested documents.
    Returns accurate answer if found, otherwise returns "I don't know" response.
    """
    if not vector_store.texts:
        logger.warning("Vector store is empty - no document ingested")
        return {
            "answer": "I don't know based on the provided documents.",
            "confidence": "low"
        }
    
    logger.info(f"Processing question: {question}")
    
    # Generate query embedding
    query_embeddings = embed_texts([question])
    query_embedding = query_embeddings[0] if query_embeddings else None
    
    if query_embedding is None:
        logger.error("Failed to generate query embedding")
        return {
            "answer": "I don't know based on the provided documents.",
            "confidence": "low"
        }
    
    # Use balanced thresholds - strict enough to reject irrelevant, but allow valid matches
    # Try progressively lower thresholds but validate relevance
    thresholds = [0.35, 0.3, 0.25, 0.2]
    results = []
    
    for threshold in thresholds:
        results = vector_store.search(
            query_embedding,
            top_k=5,
            min_score=threshold
        )
        if results:
            top_score = results[0]["score"]
            logger.info(f"Found {len(results)} results with threshold {threshold} (top score: {top_score:.3f})")
            break
    
    # If no results, try one more time with very low threshold but we'll validate strictly
    if not results:
        results = vector_store.search(
            query_embedding,
            top_k=3,
            min_score=0.15  # Very low, but we'll validate
        )
        if results:
            logger.info(f"Found {len(results)} results with low threshold (will validate strictly)")
    
    # If still no results, return "I don't know"
    if not results:
        logger.warning("No chunks found at all")
        return {
            "answer": "I don't know based on the provided documents.",
            "confidence": "low"
        }
    
    # Extract context from top results
    context_chunks = [r["text"] for r in results]
    scores = [r["score"] for r in results]
    avg_score = sum(scores) / len(scores) if scores else 0
    top_score = scores[0] if scores else 0
    
    # STRICT RELEVANCE VALIDATION
    # Extract important question keywords (words > 3 chars, excluding common words)
    common_words = {'what', 'which', 'who', 'where', 'when', 'how', 'why', 'is', 'are', 'was', 'were', 'the', 'a', 'an', 'he', 'she', 'his', 'her'}
    question_words = [w.lower() for w in question.split() if len(w) > 2 and w.lower() not in common_words]
    question_lower = question.lower()
    
    # For very specific questions (like "refund policy"), check if keywords are in chunks
    # For general questions (like "experience"), be more lenient
    is_specific_question = any(word in question_lower for word in ['refund', 'policy', 'policy', 'capital', 'founder', 'email', 'phone', 'address'])
    
    # Check if chunks contain question keywords
    relevant_chunks = []
    for chunk, score in zip(context_chunks, scores):
        chunk_lower = chunk.lower()
        keyword_matches = sum(1 for keyword in question_words if keyword in chunk_lower)
        
        # For specific questions, require keyword matches
        # For general questions, accept if similarity is reasonable
        if is_specific_question:
            if keyword_matches > 0:
                relevant_chunks.append((chunk, score))
        else:
            # General question - accept if similarity is decent or has some keywords
            if keyword_matches > 0 or score >= 0.25:
                relevant_chunks.append((chunk, score))
    
    # STRICT: For specific questions not in document, reject if no keyword matches
    if is_specific_question and not relevant_chunks:
        logger.warning(f"Specific question '{question}' has no keyword matches. Top score: {top_score:.3f}")
        return {
            "answer": "I don't know based on the provided documents.",
            "confidence": "low"
        }
    
    # Use relevant chunks if we filtered any
    if relevant_chunks and len(relevant_chunks) < len(context_chunks):
        context_chunks = [chunk for chunk, _ in relevant_chunks]
        scores = [score for _, score in relevant_chunks]
        avg_score = sum(scores) / len(scores) if scores else 0
        logger.info(f"Using {len(context_chunks)} relevant chunks (filtered from {len(results)})")
    elif not relevant_chunks:
        # No filtering, use all chunks
        logger.info(f"Using all {len(context_chunks)} chunks (no filtering needed)")
    
    logger.info(f"Using {len(context_chunks)} chunks with avg score {avg_score:.3f}, top score {top_score:.3f}")
    
    # Build prompt with strict instructions
    prompt = build_prompt(context_chunks, question)
    
    # Generate answer
    answer = generate_answer(prompt)
    logger.info(f"Generated answer (length: {len(answer)})")
    
    # STRICT ANSWER VALIDATION
    answer_lower = answer.lower().strip()
    
    # Check if answer explicitly says "I don't know"
    if "i don't know based on the provided documents" in answer_lower:
        logger.info("Model explicitly returned 'don't know'")
        return {
            "answer": "I don't know based on the provided documents.",
            "confidence": "low"
        }
    
    # Validate answer relevance - STRICT for specific questions
    if is_specific_question:
        # For specific questions, answer must contain question keywords
        answer_contains_keywords = any(keyword in answer_lower for keyword in question_words)
        if not answer_contains_keywords and top_score < 0.3:
            logger.warning(f"Specific question answer doesn't contain keywords. Top score: {top_score:.3f}")
            return {
                "answer": "I don't know based on the provided documents.",
                "confidence": "low"
            }
    
    # Additional check: if answer is just random text from document, reject it
    # Check if answer length is reasonable and contains meaningful content
    if len(answer.strip()) < 10:
        logger.warning("Answer too short, likely not meaningful")
        return {
            "answer": "I don't know based on the provided documents.",
            "confidence": "low"
        }
    
    # Determine confidence based on similarity scores
    # For semantic embeddings, scores of 0.2-0.4 are often meaningful
    if avg_score >= 0.45 and top_score >= 0.4:
        confidence = "high"
    elif avg_score >= 0.3 and top_score >= 0.25:
        confidence = "medium"
    elif top_score >= 0.2:
        confidence = "low"
    else:
        # Very low score - only reject if it's a specific question with no keywords
        if is_specific_question:
            logger.warning(f"Very low similarity ({top_score:.3f}) for specific question")
            return {
                "answer": "I don't know based on the provided documents.",
                "confidence": "low"
            }
        confidence = "low"
    
    logger.info(f"Returning answer with {confidence} confidence (avg: {avg_score:.3f}, top: {top_score:.3f})")
    return {
        "answer": answer.strip(),
        "confidence": confidence
    }
