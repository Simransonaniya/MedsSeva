from typing import Any, Dict, List, Optional

from app.repositories.test_repository import TestRepository


class TestService:
    def __init__(self) -> None:
        self.repo = TestRepository()

    async def list_tests(self, limit: int = 100) -> List[Dict[str, Any]]:
        return await self.repo.get_all(limit=limit)

    async def get_test(self, test_id: str) -> Optional[Dict[str, Any]]:
        return await self.repo.get_by_id(test_id)

    async def search_tests(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        return await self.repo.search_by_text(query, limit=limit)

    async def get_by_category(self, category: str, limit: int = 20) -> List[Dict[str, Any]]:
        return await self.repo.get_by_category(category, limit=limit)

    async def get_under_price(self, max_price: float, limit: int = 20) -> List[Dict[str, Any]]:
        return await self.repo.get_by_price_range(max_price=max_price, limit=limit)

    async def get_preparation_info(self, test_id: str) -> Optional[Dict[str, Any]]:
        test = await self.repo.get_by_id(test_id)
        if not test:
            return None
        return {
            "test_name": test["name"],
            "fasting_required": test.get("fasting_required", False),
            "preparation": test.get("preparation", "No special preparation required."),
            "sample_type": test.get("sample_type", "Blood"),
        }


test_service = TestService()
