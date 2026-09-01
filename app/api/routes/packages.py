from typing import List

from fastapi import APIRouter, Query

from app.exceptions import NotFoundException
from app.schemas.package import (
    PackageCompareResponse,
    PackageDetailResponse,
    PackageListResponse,
    PackageOut,
)
from app.services.package_service import package_service

router = APIRouter(prefix="/api/v1/packages", tags=["Packages"])


def _to_out(doc: dict) -> PackageOut:
    return PackageOut(
        package_id=doc["package_id"],
        package_name=doc["package_name"],
        description=doc.get("description", ""),
        tests_count=doc["tests_count"],
        price=doc["price"],
        original_price=doc.get("original_price"),
        discount=doc.get("discount", 0.0),
        category=doc["category"],
        included_tests=doc.get("included_tests", []),
        preparation=doc.get("preparation", "No special preparation required."),
        report_time=doc.get("report_time", "24-48 hours"),
        is_demo_data=doc.get("is_demo_data", True),
    )


@router.get("", response_model=PackageListResponse)
async def list_packages(limit: int = Query(default=100, le=200)) -> PackageListResponse:
    packages = await package_service.list_packages(limit=limit)
    return PackageListResponse(count=len(packages), packages=[_to_out(p) for p in packages])


@router.get("/search", response_model=PackageListResponse)
async def search_packages(q: str = Query(..., min_length=1)) -> PackageListResponse:
    packages = await package_service.search_packages(q)
    return PackageListResponse(count=len(packages), packages=[_to_out(p) for p in packages])


@router.get("/compare", response_model=PackageCompareResponse)
async def compare_packages(ids: str = Query(..., description="Comma-separated package IDs")) -> PackageCompareResponse:
    id_list: List[str] = [i.strip() for i in ids.split(",") if i.strip()]
    if len(id_list) < 2:
        raise NotFoundException("Please provide at least two package IDs to compare")
    packages = await package_service.compare(id_list)
    if len(packages) < 2:
        raise NotFoundException("One or more of the provided package IDs were not found")
    return PackageCompareResponse(packages=[_to_out(p) for p in packages])


@router.get("/{package_id}", response_model=PackageDetailResponse)
async def get_package(package_id: str) -> PackageDetailResponse:
    package = await package_service.get_package(package_id)
    if not package:
        raise NotFoundException(f"Package '{package_id}' not found")
    return PackageDetailResponse(package=_to_out(package))
