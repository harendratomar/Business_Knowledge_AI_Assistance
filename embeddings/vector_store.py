# import numpy as np 
# from sklearn.metrics.pairwise import cosine_similarity

# class VectorStore:
#     def __init__(self):
#         self.vectors = []
#         self.texts = []
    
#     def add(self, embeddings, texts):
#         self.vectors.extend(embeddings)
#         self.texts.extend(texts)
        
#     def search(self, query_embedding, top_k=3):
#         vectors = np.array(self.vectors)
#         similarities = cosine_similarity([query_embedding], vectors)[0]
        
#         top_indices = similarities.argsort()[::-1][:top_k]
        
#         return [
#             (self.texts[i], similarities[i])
#             for i in top_indices
#         ]

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import logging

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self):
        self.vectors = []
        self.texts = []
        self._vectors_array = None  # Cached numpy array for faster searches

    def clear(self):
        """Clear all stored vectors and texts."""
        self.vectors = []
        self.texts = []
        self._vectors_array = None
        logger.info("Vector store cleared")

    def add(self, embeddings, texts):
        """
        Add embeddings and texts to the store.
        For new document uploads, clear existing data first.
        """
        # Clear existing data when adding new document
        if self.vectors:
            logger.info("Clearing existing document data before adding new document")
            self.clear()
        
        if len(embeddings) != len(texts):
            raise ValueError(f"Mismatch: {len(embeddings)} embeddings but {len(texts)} texts")
        
        self.vectors.extend(embeddings)
        self.texts.extend(texts)
        self._vectors_array = None  # Reset cache
        logger.info(f"Added {len(embeddings)} vectors to store (total: {len(self.vectors)})")

    def search(self, query_embedding, top_k=5, min_score=0.2):
        """
        Search for similar vectors using cosine similarity.
        Returns matches above min_score threshold, sorted by score.
        
        Args:
            query_embedding: Query vector to search for
            top_k: Number of top results to return
            min_score: Minimum similarity score threshold (0-1)
        
        Returns:
            List of dicts with 'text' and 'score' keys, sorted by score (descending)
        """
        if not self.vectors:
            logger.warning("Vector store is empty")
            return []
        
        # Use cached array if available, otherwise create it
        if self._vectors_array is None:
            self._vectors_array = np.array(self.vectors)
            logger.debug(f"Created vectors array with shape {self._vectors_array.shape}")
        
        # Calculate cosine similarities
        similarities = cosine_similarity([query_embedding], self._vectors_array)[0]
        
        # Get top-k indices sorted by similarity (descending)
        ranked_indices = similarities.argsort()[::-1]
        
        results = []
        # Check more candidates to ensure we get enough results above threshold
        candidates_to_check = min(top_k * 3, len(ranked_indices))
        
        for idx in ranked_indices[:candidates_to_check]:
            score = float(similarities[idx])
            if score >= min_score:
                results.append({
                    "text": self.texts[idx],
                    "score": score
                })
                if len(results) >= top_k:
                    break
        
        # Sort results by score (descending) to ensure best results first
        results.sort(key=lambda x: x["score"], reverse=True)
        
        logger.debug(f"Found {len(results)} results above threshold {min_score} (checked {candidates_to_check} candidates)")
        if results:
            logger.debug(f"Score range: {results[0]['score']:.3f} - {results[-1]['score']:.3f}")
        
        return results
