from pydantic import BaseModel
from typing import Optional, Any


class ChatMessage(BaseModel):
    role: str  # user, assistant
    content: str


class ChatRequest(BaseModel):
    message: str
    session_id: str
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    message: str
    tool_calls: list[dict[str, Any]] = []
    products: list[dict[str, Any]] = []


class SummarizeRequest(BaseModel):
    product_id: str
    language: str = "ko"  # ko, en


class SummarizeResponse(BaseModel):
    product_id: str
    summary: str
    language: str


class TranslateRequest(BaseModel):
    text: str
    target_language: str = "en"  # ko, en


class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    target_language: str
