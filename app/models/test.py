from typing import List, Optional

from pydantic import BaseModel, Field


class TestModel(BaseModel):
    id: str
    name: str
    category: str
    description: Optional[str] = ""
    price: float
    original_price: Optional[float] = None
    discount_percentage: Optional[float] = 0.0
    number_of_tests: int = 1
    sample_type: Optional[str] = "Blood"
    fasting_required: bool = False
    preparation: Optional[str] = "No special preparation required."
    report_time: Optional[str] = "24 hours"
    suitable_for: Optional[List[str]] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    related_tests: List[str] = Field(default_factory=list)
    active: bool = True
    is_demo_data: bool = True
