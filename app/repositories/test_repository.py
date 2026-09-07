from typing import Any, Dict, List, Optional

from app.db.mongodb import get_database


class TestRepository:
    """All MongoDB access for the `tests` collection lives here.
    No other layer should query Mongo directly for tests."""

    @property
    def collection(self):
        return get_database().tests

    async def get_all(self, limit: int = 100, active_only: bool = True) -> List[Dict[str, Any]]:
        query = {"active": True} if active_only else {}
        cursor = self.collection.find(query).limit(limit)
        return [doc async for doc in cursor]

    async def get_by_id(self, test_id: str) -> Optional[Dict[str, Any]]:
        return await self.collection.find_one({"id": test_id, "active": True})

    async def search_by_text(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        cursor = self.collection.find(
            {"$text": {"$search": query}, "active": True},
            {"score": {"$meta": "textScore"}},
        ).sort([("score", {"$meta": "textScore"})]).limit(limit)
        results = [doc async for doc in cursor]
        if results:
            return results
        # Fallback: case-insensitive regex on name/keywords if text index misses
        regex_cursor = self.collection.find(
            {
                "active": True,
                "$or": [
                    {"name": {"$regex": query, "$options": "i"}},
                    {"keywords": {"$regex": query, "$options": "i"}},
                    {"category": {"$regex": query, "$options": "i"}},
                ],
            }
        ).limit(limit)
        return [doc async for doc in regex_cursor]

    async def search_by_keywords(self, keywords: List[str], limit: int = 10) -> List[Dict[str, Any]]:
        if not keywords:
            return []
        cursor = self.collection.find(
            {"active": True, "keywords": {"$in": keywords}}
        ).limit(limit)
        return [doc async for doc in cursor]

    async def get_by_category(self, category: str, limit: int = 20) -> List[Dict[str, Any]]:
        cursor = self.collection.find(
            {"active": True, "category": {"$regex": f"^{category}$", "$options": "i"}}
        ).limit(limit)
        results = [doc async for doc in cursor]
        if results:
            return results
        base_name = category.lower().removesuffix(" test").strip()
        fallback_cursor = self.collection.find(
            {
                "active": True,
                "$or": [
                    {"category": {"$regex": category, "$options": "i"}},
                    {"category": {"$regex": base_name, "$options": "i"}},
                    {"keywords": {"$regex": base_name, "$options": "i"}},
                ],
            }
        ).limit(limit)
        return [doc async for doc in fallback_cursor]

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

    async def insert_many_if_not_exists(self, tests: List[Dict[str, Any]]) -> int:
        inserted = 0
        for test in tests:
            existing = await self.collection.find_one({"id": test["id"]})
            if not existing:
                await self.collection.insert_one(test)
                inserted += 1
        return inserted
