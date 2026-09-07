import re
from typing import Tuple

from app.core.constants import GREETING_KEYWORDS, Intent

HINDI_UNICODE_RANGE = re.compile(r"[\u0900-\u097F]")

HINGLISH_MARKERS = [
    "hai", "kya", "kaise", "kaun", "kaunsa", "kaunsi", "chahiye", "karwana",
    "kitne", "kitna", "ka", "ke", "ki", "mujhe", "mera", "meri", "mere",
    "papa", "mummy", "abhi", "please", "bhai",
]

PRICE_KEYWORDS = ["price", "cost", "how much", "kitna", "kitne", "kitna ka", "rate", "charge", "fees", "paisa", "paise", "rupiya"]
SEARCH_KEYWORDS = ["show", "list", "find", "search", "available", "dikhao", "batao"]
RECOMMEND_KEYWORDS = [
    "which test", "what test", "suggest", "recommend", "should i take", "kaunsa test",
    "kya test", "test karwana", "suitable for",
]
PACKAGE_KEYWORDS = ["package", "full body", "profile", "panel", "checkup", "check up"]
CATEGORY_KEYWORDS = ["category", "categories", "type of test", "kis category"]
COMPARE_KEYWORDS = ["compare", "vs", "versus", "better", "difference between", "which is better"]
PREP_KEYWORDS = ["fasting", "preparation", "prepare", "empty stomach", "khana khaye", "fast karna"]
REPORT_TIME_KEYWORDS = ["report time", "how long", "when will i get", "report kab", "result kab"]
BOOKING_KEYWORDS = ["book", "booking", "schedule", "appointment", "order", "cart"]
FAMILY_KEYWORDS = ["father", "mother", "papa", "mummy", "husband", "wife", "son", "daughter",
                    "brother", "sister", "family member", "for my"]
REPORT_KEYWORDS = ["my report", "invoice", "download report", "report status"]
PRESCRIPTION_KEYWORDS = ["prescription", "upload prescription", "doctor's prescription"]


def detect_language(text: str) -> str:
    if HINDI_UNICODE_RANGE.search(text):
        return "hi"
    lowered = text.lower()
    hinglish_hits = sum(1 for marker in HINGLISH_MARKERS if re.search(rf"\b{marker}\b", lowered))
    if hinglish_hits >= 1:
        return "hinglish"
    return "en"


def _contains_any(text: str, keywords) -> bool:
    return any(kw in text for kw in keywords)


def detect_intent(text: str) -> str:
    """Rule-based intent classifier. Fast, deterministic, no LLM call."""
    lowered = text.lower().strip()

    if not lowered:
        return Intent.UNKNOWN

    if any(re.fullmatch(rf"{g}[!. ]*", lowered) or lowered.startswith(g + " ") or lowered == g
           for g in GREETING_KEYWORDS):
        return Intent.GREETING

    if _contains_any(lowered, PRESCRIPTION_KEYWORDS):
        return Intent.PRESCRIPTION_RELATED

    if _contains_any(lowered, REPORT_KEYWORDS):
        return Intent.REPORT_RELATED

    if _contains_any(lowered, BOOKING_KEYWORDS):
        return Intent.BOOKING_RELATED

    if _contains_any(lowered, COMPARE_KEYWORDS) and _contains_any(lowered, PACKAGE_KEYWORDS):
        return Intent.PACKAGE_COMPARISON

    if _contains_any(lowered, PREP_KEYWORDS):
        return Intent.PREPARATION_QUESTION

    if _contains_any(lowered, REPORT_TIME_KEYWORDS):
        return Intent.REPORT_TIME_QUESTION

    if _contains_any(lowered, CATEGORY_KEYWORDS):
        return Intent.CATEGORY_SEARCH

    if _contains_any(lowered, PACKAGE_KEYWORDS) and _contains_any(lowered, PRICE_KEYWORDS):
        return Intent.PACKAGE_PRICE

    if _contains_any(lowered, PACKAGE_KEYWORDS):
        return Intent.PACKAGE_SEARCH

    if _contains_any(lowered, PRICE_KEYWORDS):
        return Intent.TEST_PRICE

    if _contains_any(lowered, RECOMMEND_KEYWORDS):
        return Intent.TEST_RECOMMENDATION

    if _contains_any(lowered, SEARCH_KEYWORDS):
        return Intent.TEST_SEARCH

    if _contains_any(lowered, FAMILY_KEYWORDS):
        return Intent.FAMILY_MEMBER_RELATED

    # Symptom-like free text (e.g. "I have fever and body pain") -> recommendation
    symptom_markers = ["fever", "pain", "cold", "cough", "vomit", "tired", "weak", "rash",
                        "bukhar", "dard", "khansi", "thakaan", "kamzori"]
    if _contains_any(lowered, symptom_markers):
        return Intent.TEST_RECOMMENDATION

    if len(lowered.split()) <= 3 and lowered.endswith("?") is False and "test" not in lowered:
        return Intent.CLARIFICATION

    return Intent.GENERAL_HEALTH_QUESTION


def analyze(text: str) -> Tuple[str, str]:
    """Returns (language, intent)."""
    language = detect_language(text)
    intent = detect_intent(text)
    return language, intent