from typing import Any, Dict, List, Optional

from app.db.mongodb import get_database


class PackageRepository:
    """All MongoDB access for the `packages` collection."""

    @property
    def collection(self):
        return get_database().packages

    async def get_all(self, limit: int = 100, active_only: bool = True) -> List[Dict[str, Any]]:
        query = {"active": True} if active_only else {}
        cursor = self.collection.find(query).limit(limit)
        return [doc async for doc in cursor]

    async def get_by_id(self, package_id: str) -> Optional[Dict[str, Any]]:
        return await self.collection.find_one({"package_id": package_id, "active": True})

    async def get_by_ids(self, package_ids: List[str]) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"package_id": {"$in": package_ids}, "active": True})
        return [doc async for doc in cursor]

    async def search_by_text(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        cursor = self.collection.find(
            {"$text": {"$search": query}, "active": True},
            {"score": {"$meta": "textScore"}},
        ).sort([("score", {"$meta": "textScore"})]).limit(limit)
        results = [doc async for doc in cursor]
        if results:
            return results
        regex_cursor = self.collection.find(
            {
                "active": True,
                "$or": [
                    {"package_name": {"$regex": query, "$options": "i"}},
                    {"category": {"$regex": query, "$options": "i"}},
                ],
            }
        ).limit(limit)
        return [doc async for doc in regex_cursor]

    async def get_by_category(self, category: str, limit: int = 20) -> List[Dict[str, Any]]:
        cursor = self.collection.find(
            {"active": True, "category": {"$regex": f"^{category}$", "$options": "i"}}
        ).limit(limit)
        return [doc async for doc in cursor]

    async def get_by_price_range(
        self, max_price: Optional[float] = None, min_price: Optional[float] = None, limit: int = 20
    ) -> List[Dict[str, Any]]:
        query: Dict[str, Any] = {"active": True}
        price_filter: Dict[str, Any] = {}
        if max_price is not None:
            price_filter["$lte"] = max_price
        if min_price is not None:
            price_filter["$gte"] = min_price
        if price_filter:
            query["price"] = price_filter
        cursor = self.collection.find(query).sort("price", 1).limit(limit)
        return [doc async for doc in cursor]

    async def get_cheapest_by_category(self, category: str) -> Optional[Dict[str, Any]]:
        cursor = self.collection.find(
            {"active": True, "category": {"$regex": f"^{category}$", "$options": "i"}}
        ).sort("price", 1).limit(1)
        results = [doc async for doc in cursor]
        return results[0] if results else None

    async def insert_many_if_not_exists(self, packages: List[Dict[str, Any]]) -> int:
        inserted = 0
        for package in packages:
            existing = await self.collection.find_one({"package_id": package["package_id"]})
            if not existing:
                await self.collection.insert_one(package)
                inserted += 1
        return inserted
