from typing import List, Optional

from pydantic import BaseModel, Field


class PackageModel(BaseModel):
    package_id: str
    package_name: str
    description: Optional[str] = ""
    tests_count: int
    price: float
    original_price: Optional[float] = None
    discount: Optional[float] = 0.0
    category: str
    included_tests: List[str] = Field(default_factory=list)
    preparation: Optional[str] = "No special preparation required."
    report_time: Optional[str] = "24-48 hours"
    active: bool = True
    is_demo_data: bool = True
