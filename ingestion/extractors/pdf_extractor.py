import pdfplumber
import logging
from tqdm import tqdm

logger = logging.getLogger(__name__)

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF file, optimized for large documents (1000+ pages).
    Includes progress tracking and error handling.
    """
    text = []
    
    try:
        with pdfplumber.open(file_path) as pdf:
            total_pages = len(pdf.pages)
            logger.info(f"Extracting text from PDF with {total_pages} pages...")
            
            # Use tqdm for progress tracking on large documents
            for page_num, page in enumerate(tqdm(pdf.pages, desc="Extracting pages", total=total_pages), 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        # Add page separator for better chunking
                        text.append(f"[Page {page_num}]\n{page_text}")
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num}: {e}")
                    continue
            
            logger.info(f"Successfully extracted text from {len(text)} pages")
            
    except Exception as e:
        logger.error(f"Error opening PDF file: {e}")
        raise
    
    if not text:
        raise ValueError("No text could be extracted from the PDF")
    
    return "\n\n".join(text)