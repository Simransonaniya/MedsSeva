from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    language: str = "auto"

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("message must not be empty")
        return v


class RecommendationItem(BaseModel):
    id: str
    type: str  # "test" | "package"
    name: str
    price: float
    original_price: Optional[float] = None
    tests_count: Optional[int] = None
    category: str
    reason: str


class ChatMetadata(BaseModel):
    intent_detection_time: Optional[float] = None
    database_time: Optional[float] = None
    rag_time: Optional[float] = None
    llm_time: Optional[float] = None
    total_time: Optional[float] = None


class ChatResponse(BaseModel):
    success: bool = True
    session_id: str
    message: str
    language: str
    intent: str
    recommendations: List[RecommendationItem] = Field(default_factory=list)
    packages: List[RecommendationItem] = Field(default_factory=list)
    possible_related_conditions: List[str] = Field(
        default_factory=list,
        description="Conditions commonly investigated for these symptoms. Educational only — "
                     "never a diagnosis of this specific person.",
    )
    suggested_questions: List[str] = Field(default_factory=list)
    safety_note: str
    is_emergency: bool = False
    metadata: Optional[ChatMetadata] = None


class RecommendationRequest(BaseModel):
    message: str
    age: Optional[int] = None
    gender: Optional[str] = None
    budget_max: Optional[float] = None


class FeedbackRequest(BaseModel):
    session_id: str
    message_id: Optional[str] = None
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None