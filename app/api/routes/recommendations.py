from typing import Any, Dict

from fastapi import APIRouter

from app.schemas.chat import RecommendationRequest
from app.services.recommendation_service import recommendation_service

router = APIRouter(prefix="/api/v1/recommendations", tags=["Recommendations"])


@router.post("")
async def get_recommendations(request: RecommendationRequest) -> Dict[str, Any]:
    tests = await recommendation_service.recommend(request.message, budget_max=request.budget_max)
    categories = recommendation_service.extract_categories(request.message)
    packages = (
        await recommendation_service.recommend_packages_for_categories(
            categories, budget_max=request.budget_max
        )
        if categories else []
    )
    related_conditions = recommendation_service.get_related_conditions(categories)
    return {
        "success": True,
        "recommended_tests": [
            {
                "id": t["id"], "name": t["name"], "price": t["price"],
                "category": t["category"], "reason": t.get("reason", ""),
            }
            for t in tests
        ],
        "recommended_packages": [
            {
                "id": p["package_id"], "name": p["package_name"], "price": p["price"],
                "category": p["category"], "tests_count": p.get("tests_count"),
            }
            for p in packages
        ],
        "possible_related_conditions": related_conditions,
        "safety_note": "Recommendations are general suggestions, not a diagnosis. "
                        "Please consult a doctor for personalized medical advice.",
    }