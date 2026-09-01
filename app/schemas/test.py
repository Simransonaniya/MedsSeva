from typing import List, Optional

from pydantic import BaseModel


class TestOut(BaseModel):
    id: str
    name: str
    category: str
    description: str
    price: float
    original_price: Optional[float] = None
    discount_percentage: Optional[float] = 0.0
    number_of_tests: int
    sample_type: str
    fasting_required: bool
    preparation: str
    report_time: str
    keywords: List[str]
    is_demo_data: bool = True


class TestListResponse(BaseModel):
    success: bool = True
    count: int
    tests: List[TestOut]


class TestDetailResponse(BaseModel):
    success: bool = True
    test: TestOut


class PreparationResponse(BaseModel):
    success: bool = True
    test_name: str
    fasting_required: bool
    preparation: str
    sample_type: str
