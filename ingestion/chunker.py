import re
import logging

logger = logging.getLogger(__name__)

def split_into_sentences(text: str):
    """
    Split text into sentences using regex.
    Handles common sentence endings and preserves context.
    Less strict filtering to preserve important short lines (like company names).
    """
    # Improved sentence splitting that handles abbreviations and common patterns
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    # Filter out empty sentences but keep short ones (important for resumes/structured docs)
    # Only filter out very short single-character or whitespace-only lines
    filtered = []
    for s in sentences:
        s_clean = s.strip()
        if s_clean and len(s_clean) > 2:  # Reduced from 10 to 2 to preserve short important lines
            filtered.append(s_clean)
    return filtered


def chunk_text(
    text: str,
    chunk_size: int = 400,  # Reduced slightly for better granularity
    overlap: int = 80  # Reduced proportionally
):
    """
    Chunk text into overlapping segments optimized for documents.
    Uses sentence-aware chunking to preserve context.
    Handles both structured documents (resumes) and unstructured (books/articles).
    
    Args:
        text: Input text to chunk
        chunk_size: Target chunk size in words (default: 400)
        overlap: Number of words to overlap between chunks (default: 80)
    
    Returns:
        List of text chunks
    """
    # First try sentence-based chunking
    sentences = split_into_sentences(text)
    
    if not sentences:
        # Fallback: split by paragraphs if sentence splitting fails
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        if paragraphs:
            # Simple paragraph-based chunking
            chunks = []
            current_chunk = []
            current_length = 0
            
            for para in paragraphs:
                para_length = len(para.split())
                if current_length + para_length <= chunk_size:
                    current_chunk.append(para)
                    current_length += para_length
                else:
                    if current_chunk:
                        chunks.append("\n\n".join(current_chunk))
                    current_chunk = [para]
                    current_length = para_length
            
            if current_chunk:
                chunks.append("\n\n".join(current_chunk))
            
            return chunks
        else:
            # Last resort: split by fixed character length
            return [text[i:i+chunk_size*5] for i in range(0, len(text), chunk_size*5-overlap*5)]
    
    chunks = []
    current_chunk = []
    current_length = 0
    
    # Calculate overlap in sentences (approximately)
    words_per_sentence = chunk_size // max(len(sentences), 1)
    overlap_sentences = max(1, overlap // max(words_per_sentence, 1)) if words_per_sentence > 0 else 1
    
    for i, sentence in enumerate(sentences):
        sentence_length = len(sentence.split())
        
        if current_length + sentence_length <= chunk_size:
            current_chunk.append(sentence)
            current_length += sentence_length
        else:
            # Save current chunk
            if current_chunk:
                chunks.append(" ".join(current_chunk))
            
            # Start new chunk with overlap
            if overlap_sentences > 0 and len(current_chunk) >= overlap_sentences:
                overlap_text = current_chunk[-overlap_sentences:]
                current_chunk = overlap_text + [sentence]
                current_length = sum(len(s.split()) for s in current_chunk)
            else:
                current_chunk = [sentence]
                current_length = sentence_length
    
    # Add final chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    
    logger.info(f"Created {len(chunks)} chunks from text (avg size: {sum(len(c.split()) for c in chunks) / len(chunks) if chunks else 0:.0f} words)")
    
    return chunks
