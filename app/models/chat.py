from typing import Any, Dict, Optional

from pydantic import BaseModel


class ParsedUserInput(BaseModel):
    raw_text: str
    cleaned_text: str
    language: str
    is_emergency: bool = False
    intent: str = "unknown"
    entities: Dict[str, Any] = {}


class TimingInfo(BaseModel):
    intent_detection_time: Optional[float] = None
    database_time: Optional[float] = None
    rag_time: Optional[float] = None
    llm_time: Optional[float] = None
    total_time: Optional[float] = None
