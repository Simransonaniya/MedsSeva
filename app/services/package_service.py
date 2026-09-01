from typing import Any, Dict, List, Optional

from app.repositories.package_repository import PackageRepository


class PackageService:
    def __init__(self) -> None:
        self.repo = PackageRepository()

    async def list_packages(self, limit: int = 100) -> List[Dict[str, Any]]:
        return await self.repo.get_all(limit=limit)

    async def get_package(self, package_id: str) -> Optional[Dict[str, Any]]:
        return await self.repo.get_by_id(package_id)

    async def search_packages(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        return await self.repo.search_by_text(query, limit=limit)

    async def get_by_category(self, category: str, limit: int = 20) -> List[Dict[str, Any]]:
        return await self.repo.get_by_category(category, limit=limit)

    async def get_under_price(self, max_price: float, limit: int = 20) -> List[Dict[str, Any]]:
        return await self.repo.get_by_price_range(max_price=max_price, limit=limit)

    async def get_cheapest_full_body(self) -> Optional[Dict[str, Any]]:
        return await self.repo.get_cheapest_by_category("Full Body")

    async def compare(self, package_ids: List[str]) -> List[Dict[str, Any]]:
        return await self.repo.get_by_ids(package_ids)


package_service = PackageService()
