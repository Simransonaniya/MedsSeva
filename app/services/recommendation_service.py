import re
from typing import Any, Dict, List, Optional

from app.repositories.package_repository import PackageRepository
from app.repositories.test_repository import TestRepository

# symptom keyword -> relevant categories (demo mapping, extend as needed)
SYMPTOM_CATEGORY_MAP: Dict[str, List[str]] = {
    "fever": ["Fever Test", "Dengue Test", "Infectious Disease"],
    "bukhar": ["Fever Test", "Dengue Test"],
    "dengue": ["Dengue Test", "Fever Test"],
    "body pain": ["Fever Test", "Dengue Test", "Orthopedics Test"],
    "dard": ["Orthopedics Test", "Fever Test"],
    "cough": ["Lung Test", "Fever Test", "Influenza Test"],
    "khansi": ["Lung Test", "Fever Test"],
    "cold": ["Fever Test", "Influenza Test"],
    "malaria": ["Infectious Disease", "Fever Test"],
    "typhoid": ["Infectious Disease", "Fever Test"],
    "hiv": ["HIV Test"],
    "tb": ["Tuberculosis Test"],
    "tuberculosis": ["Tuberculosis Test"],
    "covid": ["COVID-19 IL-6", "Fever Test"],
    "tired": ["Vitamin Test", "Thyroid Test", "Anemia Test", "Fatigue"],
    "tiredness": ["Vitamin Test", "Thyroid Test", "Anemia Test", "Fatigue"],
    "weakness": ["Vitamin Test", "Anemia Test", "Fatigue"],
    "kamzori": ["Vitamin Test", "Anemia Test"],
    "thakaan": ["Fatigue", "Vitamin Test"],
    "rash": ["Dengue Test", "Allergy Test"],
    "vomiting": ["Fever Test", "Gastro Test"],
    "vomit": ["Fever Test", "Gastro Test"],
    "diabetes": ["Diabetes Test"],
    "sugar": ["Diabetes Test"],
    "thyroid": ["Thyroid Test"],
    "heart": ["Heart Test", "Cardiology Test"],
    "chest": ["Heart Test", "Cardiology Test"],
    "kidney": ["Kidney Test", "Nephrology"],
    "liver": ["Liver Test"],
    "pregnancy": ["Pregnancy Test"],
    "hormone": ["Hormone Test"],
    "allergy": ["Allergy Test"],
    "vitamin": ["Vitamin Test"],
    "bone": ["Bone Health Test"],
    "joint pain": ["Bone Health Test", "Orthopedics Test"],
    "hair fall": ["Hormone Test", "Vitamin Test", "Thyroid Test"],
    "anemia": ["Anemia Test"],
    "weight": ["Obesity", "Thyroid Test"],
    "chakkar": ["Heart Test", "Anemia Test", "Vitamin Test", "Hypertension"],
    "dizzy": ["Heart Test", "Anemia Test", "Vitamin Test", "Hypertension"],
    "dizziness": ["Heart Test", "Anemia Test", "Vitamin Test", "Hypertension"],
    "giddiness": ["Heart Test", "Anemia Test", "Vitamin Test", "Hypertension"],
    "headache": ["Fever Test", "Hypertension"],
    "sirdard": ["Fever Test", "Hypertension"],
    "nausea": ["Gastro Test", "Fever Test"],
    "loose motion": ["Gastro Test"],
    "diarrhea": ["Gastro Test"],
    "acidity": ["Gastro Test"],
}

DURATION_PATTERN = re.compile(r"(\d+)\s*(day|days|hour|hours|week|weeks)", re.IGNORECASE)

# category -> conditions doctors commonly investigate using tests in that category.
# EDUCATIONAL ONLY — never presented as a diagnosis. Always shown alongside test
# suggestions with a "commonly investigated for" framing, never "you have X".
CATEGORY_CONDITION_MAP: Dict[str, List[str]] = {
    "Fever Test": ["viral infection", "dengue", "malaria", "typhoid"],
    "Dengue Test": ["dengue"],
    "Infectious Disease": ["malaria", "typhoid", "viral infection", "bacterial infection"],
    "Influenza Test": ["influenza (flu)"],
    "COVID-19 IL-6": ["COVID-19"],
    "Lung Test": ["respiratory infection", "asthma", "bronchitis"],
    "Diabetes Test": ["type 2 diabetes", "prediabetes"],
    "Thyroid Test": ["hypothyroidism", "hyperthyroidism"],
    "Vitamin Test": ["vitamin D deficiency", "vitamin B12 deficiency"],
    "Anemia Test": ["iron-deficiency anemia", "anemia"],
    "Fatigue": ["anemia", "thyroid disorder", "vitamin deficiency"],
    "Heart Test": ["high cholesterol", "cardiovascular risk"],
    "Cardiology Test": ["cardiac arrhythmia", "cardiovascular risk"],
    "Kidney Test": ["kidney dysfunction"],
    "Nephrology": ["kidney dysfunction"],
    "Liver Test": ["liver dysfunction", "hepatitis"],
    "Pregnancy Test": ["pregnancy"],
    "Hormone Test": ["hormonal imbalance"],
    "Allergy Test": ["allergic reaction", "food or environmental allergy"],
    "Bone Health Test": ["osteoporosis", "calcium deficiency"],
    "Orthopedics Test": ["joint inflammation", "musculoskeletal strain"],
    "Obesity": ["metabolic syndrome"],
    "HIV Test": ["HIV infection"],
    "Tuberculosis Test": ["tuberculosis"],
    "Gastro Test": ["gastroenteritis", "food-borne infection"],
    "Immunity Test": ["inflammation", "infection"],
    "Blood Disorder": ["anemia", "blood clotting disorder"],
}


class RecommendationService:
    def __init__(self) -> None:
        self.test_repo = TestRepository()
        self.package_repo = PackageRepository()

    def extract_categories(self, text: str) -> List[str]:
        lowered = text.lower()
        categories: List[str] = []
        for symptom, cats in SYMPTOM_CATEGORY_MAP.items():
            if symptom in lowered:
                for c in cats:
                    if c not in categories:
                        categories.append(c)
        return categories

    def extract_duration_days(self, text: str) -> Optional[int]:
        match = DURATION_PATTERN.search(text)
        if not match:
            return None
        value, unit = match.groups()
        value = int(value)
        unit = unit.lower()
        if "week" in unit:
            return value * 7
        if "hour" in unit:
            return max(1, value // 24)
        return value

    def get_related_conditions(self, categories: List[str], max_items: int = 5) -> List[str]:
        """Educational only: conditions doctors commonly investigate for the matched
        categories. This is NEVER a diagnosis of the specific person — it must always
        be surfaced with 'commonly investigated for' framing, paired with test
        suggestions and a doctor-consultation note."""
        conditions: List[str] = []
        for category in categories:
            for condition in CATEGORY_CONDITION_MAP.get(category, []):
                if condition not in conditions:
                    conditions.append(condition)
        return conditions[:max_items]

    def _score_test(self, test: Dict[str, Any], matched_categories: List[str], budget_max: Optional[float]) -> float:
        score = 0.0
        if test.get("category") in matched_categories:
            score += 2.0
        if budget_max is not None and test.get("price", 0) <= budget_max:
            score += 1.0
        # Slight boost for cheaper, more commonly ordered single tests
        if test.get("number_of_tests", 1) == 1:
            score += 0.5
        return score

    async def recommend(
        self,
        message: str,
        budget_max: Optional[float] = None,
        top_n: int = 5,
    ) -> List[Dict[str, Any]]:
        categories = self.extract_categories(message)

        candidates: List[Dict[str, Any]] = []
        seen_ids = set()

        # Path A: symptom -> category mapping (e.g. "fever" -> Fever Test, Dengue Test)
        for category in categories:
            tests = await self.test_repo.get_by_category(category, limit=10)
            for t in tests:
                if t["id"] not in seen_ids:
                    seen_ids.add(t["id"])
                    candidates.append(t)

        # Path B: direct catalog text search on the raw message. This is what catches
        # explicit test-name mentions ("dengue test", "thyroid test cost") that don't
        # contain a recognized symptom keyword. Without this, a direct test-name query
        # can reach the LLM with an empty catalog context, risking an invented price.
        text_matches = await self.test_repo.search_by_text(message, limit=5)
        for t in text_matches:
            if t["id"] not in seen_ids:
                seen_ids.add(t["id"])
                candidates.append({**t, "_text_match": True})

        if not candidates:
            return []

        scored = []
        for t in candidates:
            s = self._score_test(t, categories, budget_max)
            if t.get("_text_match"):
                s += 3.0  # direct name match is a stronger signal than category inference
            reason = self._build_reason(t, categories)
            scored.append({**t, "score": s, "reason": reason})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_n]

    def _build_reason(self, test: Dict[str, Any], categories: List[str]) -> str:
        category = test.get("category", "")
        if category in categories:
            return f"Commonly considered for {category.lower()} related concerns."
        return "May be relevant based on your query."

    async def recommend_packages_for_categories(
        self, categories: List[str], budget_max: Optional[float] = None, top_n: int = 3
    ) -> List[Dict[str, Any]]:
        candidates: List[Dict[str, Any]] = []
        seen_ids = set()
        for category in categories:
            packages = await self.package_repo.get_by_category(category, limit=5)
            for p in packages:
                if p["package_id"] not in seen_ids:
                    seen_ids.add(p["package_id"])
                    candidates.append(p)

        if budget_max is not None:
            candidates = [p for p in candidates if p.get("price", 0) <= budget_max]

        candidates.sort(key=lambda p: p.get("price", 0))
        return candidates[:top_n]


recommendation_service = RecommendationService()