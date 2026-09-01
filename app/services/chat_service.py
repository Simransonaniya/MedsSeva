import logging
import re
import time
from typing import Any, Dict, List, Optional

from app.ai.embeddings import get_embedding_model  # noqa: F401  (ensures model warms up on import if needed)
from app.ai.intent import analyze
from app.ai import localization as loc
from app.ai.llm import get_llm_provider
from app.ai.prompts import SYSTEM_PROMPT, build_user_prompt
from app.ai.rag import rag_service
from app.ai.router import get_handling_path
from app.core.constants import Intent
from app.core.security import sanitize_text
from app.services.package_service import package_service
from app.services.recommendation_service import recommendation_service
from app.services.safety_service import safety_service
from app.services.session_service import session_service
from app.services.test_service import test_service

logger = logging.getLogger(__name__)

PRICE_LIMIT_PATTERN = re.compile(r"(?:under|below|less than|se kam|तक)\s*(?:rs\.?|₹|inr)?\s*(\d+)", re.IGNORECASE)
TEST_NAME_HINT_PATTERN = re.compile(r"([a-zA-Z ]{3,40}?)\s*(?:test|check|checkup)", re.IGNORECASE)

SUGGESTED_QUESTIONS_DEFAULT = [
    "Show fever tests",
    "What full body packages do you have?",
    "Show tests under ₹1000",
]


class ChatService:
    def __init__(self) -> None:
        self.llm = get_llm_provider()

    async def handle_message(
        self,
        message: str,
        session_id: Optional[str],
        user_id: Optional[str],
        language_pref: str = "auto",
    ) -> Dict[str, Any]:
        timing: Dict[str, float] = {}
        start_total = time.perf_counter()

        cleaned = sanitize_text(message)

        session = await session_service.get_or_create_session(session_id, user_id)
        sid = session["session_id"]

        t0 = time.perf_counter()
        language, intent = analyze(cleaned)
        if language_pref != "auto" and language_pref in ("en", "hi", "hinglish"):
            language = language_pref
        timing["intent_detection_time"] = round(time.perf_counter() - t0, 4)

        await session_service.append_message(sid, "user", cleaned, intent=intent, language=language)

        # --- Emergency short-circuit ---
        if safety_service.check_emergency(cleaned):
            response_text = safety_service.get_emergency_message()
            await session_service.append_message(sid, "assistant", response_text, intent=Intent.EMERGENCY)
            timing["total_time"] = round(time.perf_counter() - start_total, 4)
            return self._build_response(
                sid, response_text, language, Intent.EMERGENCY, [], [],
                ["Call emergency services", "Find nearest hospital"], is_emergency=True, timing=timing,
            )

        path = get_handling_path(intent)

        if path == "deterministic":
            result = await self._handle_deterministic(intent, cleaned, language, timing)
        elif path == "complex":
            result = await self._handle_complex(intent, cleaned, sid, language, timing)
        elif path == "stub":
            result = self._handle_stub(intent)
        elif path == "clarification":
            result = {
                "message": "Could you tell me a bit more? For example, which symptom or test you're asking about.",
                "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
            }
        else:
            result = {
                "message": "I'm not fully sure I understood that. I can help with test prices, "
                            "packages, symptoms, and preparation questions. Could you rephrase?",
                "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
            }

        final_message = safety_service.sanitize_llm_output(result["message"])
        await session_service.append_message(sid, "assistant", final_message, intent=intent, language=language)

        timing["total_time"] = round(time.perf_counter() - start_total, 4)

        return self._build_response(
            sid, final_message, language, intent,
            result.get("recommendations", []), result.get("packages", []),
            result.get("suggested_questions", SUGGESTED_QUESTIONS_DEFAULT),
            is_emergency=False, timing=timing,
            possible_related_conditions=result.get("possible_related_conditions", []),
        )

    # ------------------------------------------------------------------
    # Deterministic path: DB is the only source of truth
    # ------------------------------------------------------------------
    async def _handle_deterministic(
        self, intent: str, text: str, language: str, timing: Dict[str, float]
    ) -> Dict[str, Any]:
        t0 = time.perf_counter()

        if intent == Intent.GREETING:
            return {
                "message": loc.greeting(language),
                "recommendations": [], "packages": [],
                "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
            }

        if intent in (Intent.TEST_PRICE, Intent.TEST_SEARCH):
            price_limit = self._extract_price_limit(text)
            if price_limit:
                tests = await test_service.get_under_price(price_limit)
                timing["database_time"] = round(time.perf_counter() - t0, 4)
                if not tests:
                    return {
                        "message": loc.no_tests_under_price(language, price_limit),
                        "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
                    }
                return {
                    "message": loc.tests_under_price_header(language, price_limit),
                    "recommendations": self._tests_to_items(tests),
                    "packages": [],
                    "suggested_questions": ["Show packages instead", "What preparation is required?"],
                }

            query = self._extract_search_query(text)
            tests = await test_service.search_tests(query or text)
            timing["database_time"] = round(time.perf_counter() - t0, 4)
            if not tests:
                return {
                    "message": loc.test_not_found(language),
                    "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
                }
            lead = tests[0]
            msg = loc.test_price_found(language, lead["name"], lead["price"], lead.get("number_of_tests", 1))
            return {
                "message": msg,
                "recommendations": self._tests_to_items(tests[:5]),
                "packages": [],
                "suggested_questions": [f"What preparation is required for {lead['name']}?", "Show similar tests"],
            }

        if intent in (Intent.PACKAGE_PRICE, Intent.PACKAGE_SEARCH):
            price_limit = self._extract_price_limit(text)
            if "cheapest" in text.lower() and "full body" in text.lower():
                pkg = await package_service.get_cheapest_full_body()
                timing["database_time"] = round(time.perf_counter() - t0, 4)
                if not pkg:
                    return {
                        "message": loc.package_not_found(language),
                        "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
                    }
                return {
                    "message": loc.cheapest_full_body(language, pkg["package_name"], pkg["price"], pkg["tests_count"]),
                    "recommendations": [], "packages": self._packages_to_items([pkg]),
                    "suggested_questions": ["Show all full body packages", "What tests are included?"],
                }

            if price_limit:
                packages = await package_service.get_under_price(price_limit)
                timing["database_time"] = round(time.perf_counter() - t0, 4)
                if not packages:
                    return {
                        "message": loc.no_packages_under_price(language, price_limit),
                        "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
                    }
                return {
                    "message": loc.packages_under_price_header(language, price_limit),
                    "recommendations": [], "packages": self._packages_to_items(packages),
                    "suggested_questions": ["Compare two of these packages", "Show cheapest full body package"],
                }

            query = self._extract_search_query(text) or text
            packages = await package_service.search_packages(query)
            timing["database_time"] = round(time.perf_counter() - t0, 4)
            if not packages:
                return {
                    "message": loc.package_not_found(language),
                    "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
                }
            return {
                "message": "Here are the packages I found:",
                "recommendations": [], "packages": self._packages_to_items(packages[:5]),
                "suggested_questions": ["Show packages under ₹3000", "Compare two of these"],
            }

        if intent == Intent.PACKAGE_COMPARISON:
            timing["database_time"] = round(time.perf_counter() - t0, 4)
            return {
                "message": "To compare packages, please use GET /api/v1/packages/compare?ids=id1,id2 "
                            "with the package IDs, or tell me the exact package names you'd like to compare.",
                "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
            }

        if intent == Intent.CATEGORY_SEARCH:
            timing["database_time"] = round(time.perf_counter() - t0, 4)
            return {
                "message": "You can browse categories such as Fever Test, Full Body, Dengue Test, Diabetes Test, "
                            "Thyroid Test, Heart Test, Vitamin Test and more. Which one would you like to explore?",
                "recommendations": [], "packages": [],
                "suggested_questions": ["Show Fever Test category", "Show Full Body packages"],
            }

        if intent == Intent.PREPARATION_QUESTION:
            query = self._extract_search_query(text) or text
            tests = await test_service.search_tests(query)
            timing["database_time"] = round(time.perf_counter() - t0, 4)
            if not tests:
                return {
                    "message": "I couldn't find that specific test. Generally, fasting tests require "
                                "8-12 hours without food, but non-fasting tests need no special preparation.",
                    "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
                }
            t = tests[0]
            return {
                "message": loc.preparation_info(
                    language, t["name"], t.get("fasting_required", False), t.get("preparation", "")
                ),
                "recommendations": self._tests_to_items([t]),
                "packages": [], "suggested_questions": [f"What is the price of {t['name']}?", "Show similar tests"],
            }

        if intent == Intent.REPORT_TIME_QUESTION:
            query = self._extract_search_query(text) or text
            tests = await test_service.search_tests(query)
            timing["database_time"] = round(time.perf_counter() - t0, 4)
            if not tests:
                return {
                    "message": "Report times vary by test — most routine tests are same-day to 24 hours, "
                                "specialized tests can take longer.",
                    "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
                }
            t = tests[0]
            return {
                "message": loc.report_time_info(language, t["name"], t.get("report_time", "24 hours")),
                "recommendations": self._tests_to_items([t]),
                "packages": [], "suggested_questions": [f"What is the price of {t['name']}?"],
            }

        timing["database_time"] = round(time.perf_counter() - t0, 4)
        return {
            "message": "I can help with that — could you give me a bit more detail?",
            "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
        }

    # ------------------------------------------------------------------
    # Complex path: recommendation engine + RAG + LLM
    # ------------------------------------------------------------------
    async def _handle_complex(
        self, intent: str, text: str, session_id: str, language: str, timing: Dict[str, float]
    ) -> Dict[str, Any]:
        t0 = time.perf_counter()
        budget_max = self._extract_price_limit(text)
        recommended_tests = await recommendation_service.recommend(text, budget_max=budget_max)
        categories = recommendation_service.extract_categories(text)
        recommended_packages = (
            await recommendation_service.recommend_packages_for_categories(categories, budget_max=budget_max)
            if categories else []
        )
        timing["database_time"] = round(time.perf_counter() - t0, 4)

        t1 = time.perf_counter()
        rag_chunks = rag_service.retrieve(text)
        timing["rag_time"] = round(time.perf_counter() - t1, 4)

        catalog_context = self._build_catalog_context(recommended_tests, recommended_packages)
        knowledge_context = "\n---\n".join(rag_chunks)
        history_text = await session_service.get_recent_history_text(session_id)
        related_conditions = recommendation_service.get_related_conditions(categories)
        related_conditions_text = ", ".join(related_conditions)

        user_prompt = build_user_prompt(
            user_message=text,
            catalog_context=catalog_context,
            knowledge_context=knowledge_context,
            conversation_history=history_text,
            related_conditions=related_conditions_text,
            response_language=language,
        )

        t2 = time.perf_counter()
        try:
            llm_text = await self.llm.generate(SYSTEM_PROMPT, user_prompt)
        except Exception as exc:  # noqa: BLE001
            logger.error("LLM generation failed, using fallback: %s", exc)
            llm_text = self._fallback_complex_message(recommended_tests, language)
        timing["llm_time"] = round(time.perf_counter() - t2, 4)

        # Hard safety net: never let a price the LLM invented reach the user. Only
        # prices that were actually present in the catalog context we handed the
        # LLM are allowed to appear in its response.
        allowed_prices = [t["price"] for t in recommended_tests] + [p["price"] for p in recommended_packages]
        if not safety_service.validate_prices(llm_text, allowed_prices):
            llm_text = self._fallback_complex_message(recommended_tests, language)

        suggested = ["Show tests under ₹1000"] if not budget_max else ["Show all fever tests"]
        suggested.append("What preparation is required?")
        if recommended_packages:
            suggested.append("Show full packages for this")

        return {
            "message": llm_text,
            "recommendations": self._tests_to_items(recommended_tests),
            "packages": self._packages_to_items(recommended_packages),
            "possible_related_conditions": related_conditions,
            "suggested_questions": suggested[:4],
        }

    def _fallback_complex_message(self, recommended_tests: List[Dict[str, Any]], language: str = "en") -> str:
        if not recommended_tests:
            return loc.llm_fallback_no_catalog(language)
        lines = [loc.llm_fallback_with_tests_intro(language)]
        for t in recommended_tests[:3]:
            lines.append(f"- {t['name']} — ₹{t['price']:.0f}")
        lines.append(loc.llm_fallback_with_tests_closing(language))
        return "\n".join(lines)

    def _handle_stub(self, intent: str) -> Dict[str, Any]:
        messages = {
            Intent.BOOKING_RELATED: "I can't complete a booking directly in chat yet, but you can book any "
                                     "test or package via POST /api/v1/bookings — I can help you decide which "
                                     "test to book first, if you'd like.",
            Intent.FAMILY_MEMBER_RELATED: "I can suggest tests for a family member — please tell me their "
                                           "symptoms, age, or the specific test you're looking for. When you're "
                                           "ready to book, the booking API accepts a 'relation' field (father, "
                                           "mother, spouse, etc.) so it's booked under their name, not yours.",
            Intent.REPORT_RELATED: "Report access isn't handled by the chatbot yet — please check the "
                                    "Reports section of the app.",
            Intent.PRESCRIPTION_RELATED: "Prescription upload isn't handled by the chatbot yet — please "
                                          "use the Upload Prescription option in the app.",
        }
        return {
            "message": messages.get(intent, "I can help with test and package questions."),
            "recommendations": [], "packages": [], "suggested_questions": SUGGESTED_QUESTIONS_DEFAULT,
        }

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _extract_price_limit(self, text: str) -> Optional[float]:
        match = PRICE_LIMIT_PATTERN.search(text)
        if match:
            return float(match.group(1))
        return None

    def _extract_search_query(self, text: str) -> Optional[str]:
        match = TEST_NAME_HINT_PATTERN.search(text)
        if match:
            return match.group(1).strip()
        return None

    def _build_catalog_context(
        self, tests: List[Dict[str, Any]], packages: List[Dict[str, Any]]
    ) -> str:
        lines = []
        for t in tests:
            lines.append(f"TEST: {t['name']} | category: {t['category']} | price: ₹{t['price']:.0f} "
                          f"| tests_included: {t.get('number_of_tests', 1)}")
        for p in packages:
            lines.append(f"PACKAGE: {p['package_name']} | category: {p['category']} | price: ₹{p['price']:.0f} "
                          f"| tests_included: {p.get('tests_count')}")
        return "\n".join(lines)

    def _tests_to_items(self, tests: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {
                "id": t["id"],
                "type": "test",
                "name": t["name"],
                "price": t["price"],
                "original_price": t.get("original_price"),
                "tests_count": t.get("number_of_tests", 1),
                "category": t["category"],
                "reason": t.get("reason", "Matches your query."),
            }
            for t in tests
        ]

    def _packages_to_items(self, packages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {
                "id": p["package_id"],
                "type": "package",
                "name": p["package_name"],
                "price": p["price"],
                "original_price": p.get("original_price"),
                "tests_count": p.get("tests_count"),
                "category": p["category"],
                "reason": p.get("reason", "Matches your query."),
            }
            for p in packages
        ]

    def _build_response(
        self,
        session_id: str,
        message: str,
        language: str,
        intent: str,
        recommendations: List[Dict[str, Any]],
        packages: List[Dict[str, Any]],
        suggested_questions: List[str],
        is_emergency: bool,
        timing: Dict[str, float],
        possible_related_conditions: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        return {
            "success": True,
            "session_id": session_id,
            "message": message,
            "language": language,
            "intent": intent,
            "recommendations": recommendations,
            "packages": packages,
            "possible_related_conditions": possible_related_conditions or [],
            "suggested_questions": suggested_questions,
            "safety_note": safety_service.get_default_safety_note(),
            "is_emergency": is_emergency,
            "metadata": timing,
        }


chat_service = ChatService()