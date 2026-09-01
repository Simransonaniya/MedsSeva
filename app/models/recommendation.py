from typing import Optional

from pydantic import BaseModel


class ScoredItem(BaseModel):
    item_id: str
    item_type: str  # "test" | "package"
    name: str
    category: str
    price: float
    score: float
    reason: str
    tests_count: Optional[int] = None
