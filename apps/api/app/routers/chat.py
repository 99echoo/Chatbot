from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.product import Product
from app.services.agent import StyleAssistantAgent
from app.services.llm import LLMService
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    SummarizeRequest,
    SummarizeResponse,
    TranslateRequest,
    TranslateResponse,
)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
):
    """Chat with the style assistant agent"""
    try:
        agent = StyleAssistantAgent(db)
        history = [{"role": m.role, "content": m.content} for m in request.history]
        result = agent.chat(request.message, history)

        return ChatResponse(
            message=result["message"],
            tool_calls=result.get("tool_calls", []),
            products=result.get("products", []),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_product(
    request: SummarizeRequest,
    db: Session = Depends(get_db),
):
    """Generate a summary of a product in Korean or English"""
    product = (
        db.query(Product).filter(Product.product_id == request.product_id).first()
    )

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    llm_service = LLMService()
    text_to_summarize = f"{product.name}. {product.description or ''}"
    summary = llm_service.summarize(text_to_summarize, request.language)

    return SummarizeResponse(
        product_id=request.product_id,
        summary=summary,
        language=request.language,
    )


@router.post("/translate", response_model=TranslateResponse)
async def translate_text(
    request: TranslateRequest,
):
    """Translate text to Korean or English"""
    llm_service = LLMService()
    translated = llm_service.translate(request.text, request.target_language)

    return TranslateResponse(
        original_text=request.text,
        translated_text=translated,
        target_language=request.target_language,
    )
