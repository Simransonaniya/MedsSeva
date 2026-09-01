from fastapi import APIRouter, Query

from app.exceptions import NotFoundException
from app.schemas.test import (
    PreparationResponse,
    TestDetailResponse,
    TestListResponse,
    TestOut,
)
from app.services.test_service import test_service

router = APIRouter(prefix="/api/v1/tests", tags=["Tests"])


def _to_out(doc: dict) -> TestOut:
    return TestOut(
        id=doc["id"],
        name=doc["name"],
        category=doc["category"],
        description=doc.get("description", ""),
        price=doc["price"],
        original_price=doc.get("original_price"),
        discount_percentage=doc.get("discount_percentage", 0.0),
        number_of_tests=doc.get("number_of_tests", 1),
        sample_type=doc.get("sample_type", "Blood"),
        fasting_required=doc.get("fasting_required", False),
        preparation=doc.get("preparation", "No special preparation required."),
        report_time=doc.get("report_time", "24 hours"),
        keywords=doc.get("keywords", []),
        is_demo_data=doc.get("is_demo_data", True),
    )


@router.get("", response_model=TestListResponse)
async def list_tests(limit: int = Query(default=100, le=200)) -> TestListResponse:
    tests = await test_service.list_tests(limit=limit)
    return TestListResponse(count=len(tests), tests=[_to_out(t) for t in tests])


@router.get("/search", response_model=TestListResponse)
async def search_tests(q: str = Query(..., min_length=1)) -> TestListResponse:
    tests = await test_service.search_tests(q)
    return TestListResponse(count=len(tests), tests=[_to_out(t) for t in tests])


@router.get("/category/{category}", response_model=TestListResponse)
async def get_tests_by_category(category: str) -> TestListResponse:
    tests = await test_service.get_by_category(category)
    return TestListResponse(count=len(tests), tests=[_to_out(t) for t in tests])


@router.get("/{test_id}", response_model=TestDetailResponse)
async def get_test(test_id: str) -> TestDetailResponse:
    test = await test_service.get_test(test_id)
    if not test:
        raise NotFoundException(f"Test '{test_id}' not found")
    return TestDetailResponse(test=_to_out(test))


@router.get("/{test_id}/preparation", response_model=PreparationResponse)
async def get_test_preparation(test_id: str) -> PreparationResponse:
    info = await test_service.get_preparation_info(test_id)
    if not info:
        raise NotFoundException(f"Test '{test_id}' not found")
    return PreparationResponse(**info)
