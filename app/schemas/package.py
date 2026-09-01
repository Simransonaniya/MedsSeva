from typing import List, Optional

from pydantic import BaseModel


class PackageOut(BaseModel):
    package_id: str
    package_name: str
    description: str
    tests_count: int
    price: float
    original_price: Optional[float] = None
    discount: Optional[float] = 0.0
    category: str
    included_tests: List[str]
    preparation: str
    report_time: str
    is_demo_data: bool = True


class PackageListResponse(BaseModel):
    success: bool = True
    count: int
    packages: List[PackageOut]


class PackageDetailResponse(BaseModel):
    success: bool = True
    package: PackageOut


class PackageCompareResponse(BaseModel):
    success: bool = True
    packages: List[PackageOut]
    comparison_note: str = (
        "Comparison is based on price, number of tests, and included tests only. "
        "It does not constitute medical advice on which package is 'better' for you."
    )
