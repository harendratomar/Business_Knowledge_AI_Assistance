from fastapi import APIRouter, UploadFile, File, HTTPException
from ingestion.extractors.pdf_extractor import extract_text_from_pdf
from ingestion.cleaner import clean_text
from backend.api.services.rag_services import ingest_document
import os
import logging
import tempfile

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and ingest a PDF document.
    Supports large documents (1000+ pages).
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Check file size (limit to 100MB for safety)
    contents = await file.read()
    file_size_mb = len(contents) / (1024 * 1024)
    
    if file_size_mb > 100:
        raise HTTPException(status_code=400, detail="File size exceeds 100MB limit")
    
    logger.info(f"Uploading PDF: {file.filename} ({file_size_mb:.2f} MB)")
    
    # Use temporary file for processing
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(contents)
            tmp_path = tmp_file.name
        
        # Extract text from PDF
        logger.info("Extracting text from PDF...")
        raw_text = extract_text_from_pdf(tmp_path)
        
        # Clean the text
        logger.info("Cleaning extracted text...")
        clean_text_content = clean_text(raw_text)
        
        # Ingest document into vector store
        logger.info("Ingesting document into vector store...")
        ingest_document(clean_text_content)
        
        # Clean up temporary file
        os.unlink(tmp_path)
        
        logger.info(f"Document '{file.filename}' ingested successfully")
        
        return {
            "message": "Document ingested successfully",
            "filename": file.filename,
            "size_mb": round(file_size_mb, 2),
            "pages_processed": raw_text.count("[Page")
        }
    
    except Exception as e:
        logger.error(f"Error processing PDF: {e}")
        # Clean up temp file if it exists
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
