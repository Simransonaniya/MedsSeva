from typing import Any, Dict, List

from fastapi import APIRouter

from app.db.mongodb import get_database
from app.services.test_service import test_service
from app.api.routes.tests import _to_out as test_to_out

router = APIRouter(prefix="/api/v1/categories", tags=["Categories"])


@router.get("")
async def list_categories() -> Dict[str, Any]:
    db = get_database()
    cursor = db.categories.find({}).sort("name", 1)
    categories: List[Dict[str, Any]] = [
        {"name": doc["name"], "description": doc.get("description", "")}
        async for doc in cursor
    ]
    return {"success": True, "count": len(categories), "categories": categories}


@router.get("/{category_name}/tests")
async def get_tests_in_category(category_name: str) -> Dict[str, Any]:
    tests = await test_service.get_by_category(category_name)
    return {
        "success": True,
        "category": category_name,
        "count": len(tests),
        "tests": [test_to_out(t) for t in tests],
    }
