from fastapi import FastAPI
from backend.api.routes.chat import router as chat_router
from backend.api.routes.upload import router as upload_router
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

app = FastAPI(
    title="Business Knowledge AI Assistant",
    version="2.0.0",
    description="AI-powered document Q&A system supporting large PDFs (1000+ pages)"
)

@app.get("/")
def health_check():
    return {
        "status": "ok",
        "message": "Business Knowledge AI is running",
        "version": "2.0.0",
        "features": [
            "Large PDF support (1000+ pages)",
            "Accurate question answering",
            "Context-aware responses"
        ]
    }

app.include_router(upload_router, prefix="/upload", tags=["Upload"])
app.include_router(chat_router, prefix="/chat", tags=["Chat"])
