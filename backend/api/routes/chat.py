from fastapi import APIRouter
from backend.api.schemas.chat import ChatRequest, ChatResponse
from backend.api.services.rag_services import answer_question

router = APIRouter()

@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    return answer_question(request.question)
