from fastapi import APIRouter, HTTPException
from ..models import AskRequest, AskResponse
from ..services import get_ai_service

router = APIRouter(prefix="/api", tags=["ai"])


@router.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):
    """
    Ask a question and get an answer with sources.
    
    Local evidence retrieval, optional FAISS, and explicitly configured Bedrock generation.
    """
    if not request.question.strip():
        raise HTTPException(status_code=422, detail="Question must not be blank")
    try:
        ai_service = get_ai_service()
        
        result = ai_service.ask_question(
            question=request.question,
            craft_id=request.craft_id
        )
        
        return AskResponse(**result)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Unable to process question"
        )
