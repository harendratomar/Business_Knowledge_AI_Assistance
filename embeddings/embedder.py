# from openai import OpenAI

# client = OpenAI()

# def embed_texts(texts: list[str]) -> list[list[float]]:
#     response = client.embeddings.create(
#         model = "text-embedding-3-large",
#         input = texts
#     )
#     return [item.embedding for item in response.data]
from sentence_transformers import SentenceTransformer
import numpy as np
import logging

logger = logging.getLogger(__name__)

# Local embedding model (optimized for semantic search)
# all-MiniLM-L6-v2 is fast and efficient for large documents
model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_texts(texts: list[str]):
    """
    Converts list of texts into embedding vectors.
    Returns a list of embedding vectors (each as a list of floats).
    Optimized for batch processing of large documents.
    """
    if not texts:
        return []
    
    logger.debug(f"Embedding {len(texts)} texts...")
    
    embeddings = model.encode(
        texts,
        show_progress_bar=len(texts) > 10,  # Only show progress for large batches
        convert_to_numpy=True,
        normalize_embeddings=True,
        batch_size=32  # Process in batches for efficiency
    )
    
    # Convert numpy array to list of lists for compatibility
    if isinstance(embeddings, np.ndarray):
        return embeddings.tolist()
    
    return embeddings
